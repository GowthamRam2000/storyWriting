"""Cloud Run Job entrypoint for linking or regenerating story images.

This job does not rewrite story text. It first links already-uploaded GCS image
blobs through the backend image proxy. If a selected page has no blob but does
have an image prompt, it can regenerate only that image slowly.
"""

from __future__ import annotations

import asyncio
import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import structlog
from firebase_admin import firestore as firebase_firestore
from google.cloud import storage
from google.cloud.firestore_v1 import FieldFilter

from app.config import Settings, get_settings
from app.models.page import Page
from app.models.story import Story
from app.services.firestore import FirestoreService
from app.services.imagen_client import ImagenClient
from app.services.storage import StorageService

logger = structlog.get_logger()


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name, "").strip().lower()
    if not raw:
        return default
    return raw in {"1", "true", "yes", "y", "on"}


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return int(raw)


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return float(raw)


def _json_default(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "model_dump"):
        return value.model_dump()
    return str(value)


class GcsManifestWriter:
    def __init__(self, settings: Settings, run_id: str) -> None:
        self.settings = settings
        self.run_id = run_id
        self.local_dir = (
            Path(os.getenv("JOB_LOCAL_OUTPUT_DIR", "/tmp/image-backfill")) / run_id
        )
        self.local_dir.mkdir(parents=True, exist_ok=True)
        self.prefix = os.getenv("JOB_GCS_PREFIX", "job-runs/image-backfill").strip("/")
        if not settings.gcs_bucket_name:
            raise RuntimeError(
                "GCS_BUCKET_NAME is required for image backfill manifests"
            )
        self._client = storage.Client(
            project=settings.gcs_project_id
            or settings.firebase_project_id
            or settings.firestore_project_id
        )
        self._bucket = self._client.bucket(settings.gcs_bucket_name)

    def save_manifest(self, manifest: dict[str, Any]) -> str:
        path = self.local_dir / "manifest.json"
        path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False, default=_json_default),
            encoding="utf-8",
        )
        blob_name = f"{self.prefix}/{self.run_id}/manifest.json"
        self._bucket.blob(blob_name).upload_from_filename(
            str(path),
            content_type="application/json",
        )
        return f"gs://{self.settings.gcs_bucket_name}/{blob_name}"


def _selected_pages(story: Story) -> list[Page]:
    prompted = [page for page in story.pages if page.image_prompt]
    if prompted:
        return prompted
    if len(story.pages) <= 3:
        return list(story.pages)
    mid = (len(story.pages) - 1) // 2
    return [story.pages[0], story.pages[mid], story.pages[-1]]


async def _list_empire_stories(
    firestore: FirestoreService,
    empire_id: str,
    limit: int,
) -> list[Story]:
    docs = (
        firestore.db.collection("stories")
        .where(filter=FieldFilter("empire_id", "==", empire_id))
        .limit(limit)
        .stream()
    )
    stories = [
        story
        for doc in docs
        if (
            story := Story.from_firestore(doc.id, doc.to_dict() or {})
        ).generation_status
        == "published"
    ]
    return sorted(stories, key=lambda story: story.created_at)


async def _ensure_page_image(
    page: Page,
    story: Story,
    storage_service: StorageService,
    imagen: ImagenClient,
    *,
    generate_missing: bool,
    sleep_seconds: float,
) -> str | None:
    blob_name = storage_service.image_blob_name(story.empire_id, story.id, page.number)
    if await storage_service.blob_exists(blob_name):
        return storage_service.proxy_url_for_blob(blob_name)

    if not generate_missing or not page.image_prompt:
        return None

    if sleep_seconds > 0:
        await asyncio.sleep(sleep_seconds)

    logger.info(
        "image_backfill.generate_missing.start", story_id=story.id, page=page.number
    )
    url = await imagen.generate_image_and_upload(
        prompt=page.image_prompt,
        empire_id=story.empire_id,
        story_id=story.id,
        page_number=page.number,
        storage=storage_service,
    )
    logger.info(
        "image_backfill.generate_missing.done", story_id=story.id, page=page.number
    )
    return url


async def _backfill_story(
    story: Story,
    firestore: FirestoreService,
    storage_service: StorageService,
    imagen: ImagenClient,
    *,
    force_proxy_urls: bool,
    generate_missing: bool,
    sleep_seconds: float,
) -> dict[str, Any]:
    selected = _selected_pages(story)
    updated_by_page: dict[int, str] = {}
    missing_pages: list[int] = []

    for page in selected:
        if page.image_url and not force_proxy_urls:
            continue
        try:
            url = await _ensure_page_image(
                page,
                story,
                storage_service,
                imagen,
                generate_missing=generate_missing,
                sleep_seconds=sleep_seconds,
            )
        except Exception as exc:
            logger.warning(
                "image_backfill.page_failed",
                story_id=story.id,
                page=page.number,
                error=str(exc)[:300],
            )
            missing_pages.append(page.number)
            continue
        if url:
            updated_by_page[page.number] = url
        else:
            missing_pages.append(page.number)

    if not updated_by_page:
        return {
            "story_id": story.id,
            "title": story.title,
            "updated": False,
            "linked": 0,
            "missing_pages": missing_pages,
        }

    updated_pages: list[Page] = []
    for page in story.pages:
        if page.number in updated_by_page:
            updated_pages.append(
                Page(
                    number=page.number,
                    content=page.content,
                    word_count=page.word_count,
                    image_url=updated_by_page[page.number],
                    image_placement=page.image_placement or "full-bleed",
                    image_prompt=page.image_prompt,
                    image_alt_text=page.image_alt_text,
                    image_description=page.image_description,
                )
            )
        else:
            updated_pages.append(page)

    cover_image_url = next(
        (page.image_url for page in updated_pages if page.image_url), None
    )
    await firestore.update_story(
        story.id,
        {
            "pages": [page.to_firestore() for page in updated_pages],
            "cover_image_url": cover_image_url,
            "updated_at": firebase_firestore.SERVER_TIMESTAMP,
        },
    )

    return {
        "story_id": story.id,
        "title": story.title,
        "updated": True,
        "linked": len(updated_by_page),
        "missing_pages": missing_pages,
    }


async def _backfill_pass(
    firestore: FirestoreService,
    storage_service: StorageService,
    imagen: ImagenClient,
    *,
    empire_id: str,
    scan_limit: int,
    force_proxy_urls: bool,
    generate_missing: bool,
    sleep_seconds: float,
) -> dict[str, Any]:
    stories = await _list_empire_stories(firestore, empire_id, scan_limit)
    results: list[dict[str, Any]] = []
    for story in stories:
        result = await _backfill_story(
            story,
            firestore,
            storage_service,
            imagen,
            force_proxy_urls=force_proxy_urls,
            generate_missing=generate_missing,
            sleep_seconds=sleep_seconds,
        )
        if result["updated"] or result["missing_pages"]:
            results.append(result)

    return {
        "story_count": len(stories),
        "stories_updated": sum(1 for result in results if result["updated"]),
        "images_linked": sum(int(result["linked"]) for result in results),
        "stories_with_missing": sum(1 for result in results if result["missing_pages"]),
        "results": results,
    }


async def main() -> int:
    os.environ.setdefault("GCS_IMAGE_URL_MODE", "proxy")

    settings = get_settings()
    if not settings.backend_public_url:
        raise RuntimeError("BACKEND_PUBLIC_URL is required for image backfill")

    empire_id = os.getenv("JOB_EMPIRE_ID", "chola-empire").strip()
    run_id = os.getenv("JOB_RUN_ID", "").strip() or datetime.now(UTC).strftime(
        "image-backfill-%Y%m%dT%H%M%SZ"
    )
    scan_limit = _env_int("IMAGE_BACKFILL_SCAN_LIMIT", 100)
    target_story_count = _env_int("IMAGE_BACKFILL_TARGET_STORY_COUNT", 0)
    max_passes = _env_int("IMAGE_BACKFILL_MAX_PASSES", 1)
    deadline_minutes = _env_float("IMAGE_BACKFILL_DEADLINE_MINUTES", 23 * 60)
    sleep_between_passes = _env_float(
        "IMAGE_BACKFILL_SLEEP_BETWEEN_PASSES_SECONDS", 300
    )
    sleep_between_generations = _env_float("IMAGE_BACKFILL_SLEEP_SECONDS", 45)
    force_proxy_urls = _env_bool("IMAGE_BACKFILL_FORCE_PROXY_URLS", True)
    generate_missing = _env_bool("IMAGE_BACKFILL_GENERATE_MISSING", True)

    firestore = FirestoreService(settings)
    storage_service = StorageService(settings)
    imagen = ImagenClient(settings)
    writer = GcsManifestWriter(settings, run_id)

    started = time.monotonic()
    manifest: dict[str, Any] = {
        "run_id": run_id,
        "started_at": datetime.now(UTC).isoformat(),
        "empire_id": empire_id,
        "target_story_count": target_story_count,
        "status": "running",
        "passes": [],
    }
    manifest["manifest_uri"] = writer.save_manifest(manifest)

    for pass_number in range(1, max_passes + 1):
        pass_result = await _backfill_pass(
            firestore,
            storage_service,
            imagen,
            empire_id=empire_id,
            scan_limit=scan_limit,
            force_proxy_urls=force_proxy_urls,
            generate_missing=generate_missing,
            sleep_seconds=sleep_between_generations,
        )
        pass_result["pass"] = pass_number
        pass_result["timestamp"] = datetime.now(UTC).isoformat()
        manifest["passes"].append(pass_result)
        manifest["latest_story_count"] = pass_result["story_count"]
        manifest["latest_stories_with_missing"] = pass_result["stories_with_missing"]
        manifest["latest_images_linked"] = pass_result["images_linked"]
        manifest["manifest_uri"] = writer.save_manifest(manifest)

        logger.info(
            "image_backfill.pass_done",
            pass_number=pass_number,
            story_count=pass_result["story_count"],
            stories_updated=pass_result["stories_updated"],
            images_linked=pass_result["images_linked"],
            stories_with_missing=pass_result["stories_with_missing"],
        )

        elapsed_minutes = (time.monotonic() - started) / 60
        target_reached = (
            target_story_count <= 0 or pass_result["story_count"] >= target_story_count
        )
        if target_reached and pass_result["stories_with_missing"] == 0:
            manifest["status"] = "complete"
            break
        if elapsed_minutes + (sleep_between_passes / 60) >= deadline_minutes:
            manifest["status"] = "deadline_reached"
            break
        if pass_number < max_passes:
            await asyncio.sleep(sleep_between_passes)
    else:
        manifest["status"] = "max_passes_reached"

    manifest["finished_at"] = datetime.now(UTC).isoformat()
    manifest["manifest_uri"] = writer.save_manifest(manifest)
    logger.info("image_backfill.done", status=manifest["status"], run_id=run_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
