"""Cloud Run Job entrypoint for unattended story generation.

This runner is intentionally sequential. Vertex/GCS/Firestore calls dominate
runtime, so parallel generation mostly increases quota pressure and failure
risk without reducing cost enough to matter.
"""

from __future__ import annotations

import asyncio
import json
import os
import time
import traceback
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import structlog
from google.cloud import storage

from app.config import Settings, get_settings
from app.pipeline.catalog import plan_catalog_wave
from app.pipeline.generator import StoryGenerator
from app.services.firestore import FirestoreService

logger = structlog.get_logger()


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


def _env_list(name: str, default: list[str]) -> list[str]:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return [part.strip() for part in raw.split(",") if part.strip()]


def _json_default(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)


def _serializable_state(state: dict[str, Any]) -> dict[str, Any]:
    serializable: dict[str, Any] = {}
    for key, value in state.items():
        if key == "empire" and value is not None and hasattr(value, "model_dump"):
            serializable[key] = value.model_dump()
        elif key == "pages" and isinstance(value, list):
            serializable[key] = [
                page.model_dump() if hasattr(page, "model_dump") else page
                for page in value
            ]
        elif isinstance(value, str | int | float | bool | list | dict | type(None)):
            serializable[key] = value
        else:
            serializable[key] = _json_default(value)
    return serializable


class GcsManifestWriter:
    """Small helper for durable job progress output."""

    def __init__(self, settings: Settings, run_id: str) -> None:
        self.settings = settings
        self.run_id = run_id
        self.local_dir = (
            Path(os.getenv("JOB_LOCAL_OUTPUT_DIR", "/tmp/story-job")) / run_id
        )
        self.local_dir.mkdir(parents=True, exist_ok=True)
        self._client = storage.Client(
            project=settings.gcs_project_id
            or settings.firebase_project_id
            or settings.firestore_project_id
        )
        if not settings.gcs_bucket_name:
            raise RuntimeError("GCS_BUCKET_NAME is required for job manifests")
        self._bucket = self._client.bucket(settings.gcs_bucket_name)
        self.prefix = os.getenv("JOB_GCS_PREFIX", "job-runs/story-generation").strip(
            "/"
        )

    def _upload_json(self, name: str, payload: dict[str, Any]) -> str:
        path = self.local_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False, default=_json_default),
            encoding="utf-8",
        )
        blob_name = f"{self.prefix}/{self.run_id}/{name}"
        self._bucket.blob(blob_name).upload_from_filename(
            str(path),
            content_type="application/json",
        )
        return f"gs://{self.settings.gcs_bucket_name}/{blob_name}"

    def save_manifest(self, manifest: dict[str, Any]) -> str:
        return self._upload_json("manifest.json", manifest)

    def save_story_state(self, index: int, state: dict[str, Any]) -> str:
        story_id = state.get("story_id") or f"attempt-{index}"
        return self._upload_json(
            f"stories/{index:03d}-{story_id}.json",
            _serializable_state(state),
        )


async def _published_count(firestore: FirestoreService, empire_id: str) -> int:
    return await firestore.count_live_stories_by_empire(empire_id)


async def _claim_directive(
    firestore: FirestoreService, empire_id: str
) -> dict[str, Any] | None:
    """Best-effort claim of one commissioned catalog premise for this attempt.

    Never abort the attempt over a claim failure — the caller falls back to
    the existing free-choice generation flow when this returns None.
    """
    try:
        return await firestore.claim_catalog_entry(empire_id)
    except Exception:
        logger.warning("story_job.catalog_claim_failed", exc_info=True)
        return None


async def _ensure_catalog_wave(
    firestore: FirestoreService, empire_id: str, settings: Settings
) -> None:
    """Keep the season catalog stocked so generation always has a planned premise queued.

    Best-effort: a planning failure (director call, embedding service, etc.)
    must never abort the generation job itself.
    """
    min_unconsumed = _env_int("JOB_CATALOG_MIN_UNCONSUMED", 5)
    try:
        planned = await firestore.list_catalog_entries(
            empire_id=empire_id, status="planned", limit=50
        )
    except Exception:
        logger.warning("story_job.catalog_wave_check_failed", exc_info=True)
        return
    if len(planned) >= min_unconsumed:
        return

    wave_size = _env_int("JOB_CATALOG_WAVE_SIZE", 20)
    try:
        accepted = await plan_catalog_wave(
            empire_id, wave_size=wave_size, settings=settings
        )
        logger.info(
            "story_job.catalog_wave_planned",
            empire_id=empire_id,
            planned_before=len(planned),
            accepted=len(accepted),
        )
    except Exception as e:
        logger.warning(
            "story_job.catalog_wave_failed",
            empire_id=empire_id,
            error=str(e)[:300],
        )


def _story_brief(state: dict[str, Any]) -> str | None:
    title = str(state.get("title") or "").strip()
    summary = str(state.get("summary") or "").strip()
    if not title or not summary:
        return None
    subtitle = str(state.get("subtitle") or "").strip()
    return f"{title} -- {subtitle}. {summary}"


def _memory_brief(memory: dict[str, Any]) -> str | None:
    """Compact structured memory for anti-repetition prompts."""
    if not isinstance(memory, dict):
        return None
    title = str(memory.get("title") or "").strip()
    plot = str(memory.get("plot_summary") or "").strip()
    fields = [
        ("protagonist_role", "Protagonist"),
        ("main_setting", "Setting"),
        ("central_object", "Object"),
        ("conflict_type", "Conflict"),
        ("relationship_core", "Relationship"),
        ("climax_mechanism", "Climax"),
    ]
    parts = [title] if title else []
    for key, label in fields:
        value = str(memory.get(key) or "").strip()
        if value:
            parts.append(f"{label}: {value}")
    if plot:
        parts.append(f"Plot: {plot}")
    return " | ".join(parts) if parts else None


async def _latest_story_briefs(
    firestore: FirestoreService,
    empire_id: str,
    limit: int,
) -> list[str]:
    """Fetch compact Firestore story index before each generation attempt."""
    briefs: list[str] = []
    seen: set[str] = set()

    def add(brief: str | None) -> None:
        if brief and brief not in seen:
            seen.add(brief)
            briefs.append(brief)

    try:
        memories = await firestore.list_story_memories_by_empire(empire_id, limit=limit)
        for memory in memories:
            add(_memory_brief(memory))
    except Exception:
        logger.warning("story_job.story_memory_refresh_failed", exc_info=True)

    try:
        stories, _ = await firestore.list_stories_by_empire(
            empire_id, limit=limit, include_retired=True
        )
        for story in stories:
            add(
                _story_brief(
                    story.model_dump() if hasattr(story, "model_dump") else story
                )
            )
    except Exception:
        logger.warning("story_job.story_brief_refresh_failed", exc_info=True)

    return briefs


async def main() -> int:
    settings = get_settings()
    empire_id = os.getenv("JOB_EMPIRE_ID", "chola-empire").strip()
    target_age = _env_int("JOB_TARGET_AGE", 14)
    max_new_successes = _env_int("JOB_MAX_NEW_STORIES", 18)
    target_published_count = _env_int("JOB_TARGET_PUBLISHED_COUNT", 20)
    max_attempts = _env_int("JOB_MAX_ATTEMPTS", max_new_successes * 3)
    max_consecutive_failures = _env_int("JOB_MAX_CONSECUTIVE_FAILURES", 6)
    deadline_minutes = _env_float("JOB_DEADLINE_MINUTES", 23 * 60)
    stop_buffer_minutes = _env_float("JOB_STOP_BUFFER_MINUTES", 20)
    page_count = _env_int("JOB_PAGE_COUNT", 0) or None
    genre_tags = _env_list("JOB_GENRE_TAGS", ["historical fiction", "adventure"])
    run_id = os.getenv("JOB_RUN_ID", "").strip() or datetime.now(UTC).strftime(
        "%Y%m%dT%H%M%SZ"
    )

    firestore = FirestoreService(settings)
    generator = StoryGenerator()
    writer = GcsManifestWriter(settings, run_id)

    start = time.monotonic()
    manifest: dict[str, Any] = {
        "run_id": run_id,
        "started_at": datetime.now(UTC).isoformat(),
        "empire_id": empire_id,
        "target_age": target_age,
        "target_published_count": target_published_count,
        "published_statuses": ["published", "completed"],
        "max_new_successes": max_new_successes,
        "max_attempts": max_attempts,
        "deadline_minutes": deadline_minutes,
        "status": "running",
        "success": 0,
        "failed": 0,
        "attempts": [],
    }

    starting_count = await _published_count(firestore, empire_id)
    manifest["starting_published_count"] = starting_count
    if starting_count >= target_published_count:
        manifest["status"] = "already_complete"
        manifest["finished_at"] = datetime.now(UTC).isoformat()
        writer.save_manifest(manifest)
        logger.info(
            "story_job.already_complete",
            empire_id=empire_id,
            starting_count=starting_count,
            target_published_count=target_published_count,
        )
        return 0

    desired_new_successes = min(
        max_new_successes,
        max(0, target_published_count - starting_count),
    )
    manifest["desired_new_successes"] = desired_new_successes
    manifest_uri = writer.save_manifest(manifest)
    logger.info(
        "story_job.start",
        empire_id=empire_id,
        starting_count=starting_count,
        desired_new_successes=desired_new_successes,
        manifest_uri=manifest_uri,
    )

    avoid_story_briefs: list[str] = []
    success = 0
    failed = 0
    consecutive_failures = 0

    await _ensure_catalog_wave(firestore, empire_id, settings)

    for attempt in range(1, max_attempts + 1):
        await _ensure_catalog_wave(firestore, empire_id, settings)

        elapsed_minutes = (time.monotonic() - start) / 60
        if elapsed_minutes >= max(1, deadline_minutes - stop_buffer_minutes):
            manifest["status"] = "stopped_before_timeout"
            logger.warning(
                "story_job.stopping_for_deadline",
                elapsed_minutes=round(elapsed_minutes, 2),
                deadline_minutes=deadline_minutes,
            )
            break

        current_count = await _published_count(firestore, empire_id)
        if success >= desired_new_successes or current_count >= target_published_count:
            manifest["status"] = "complete"
            break

        logger.info(
            "story_job.attempt_start",
            attempt=attempt,
            success=success,
            failed=failed,
            current_published_count=current_count,
        )

        entry: dict[str, Any] = {
            "attempt": attempt,
            "started_at": datetime.now(UTC).isoformat(),
            "current_published_count": current_count,
        }
        try:
            refreshed_briefs = await _latest_story_briefs(
                firestore,
                empire_id,
                limit=settings.story_memory_limit_per_empire,
            )
            merged_briefs = list(refreshed_briefs)
            seen_briefs = set(merged_briefs)
            for brief in avoid_story_briefs:
                if brief not in seen_briefs:
                    merged_briefs.append(brief)
                    seen_briefs.add(brief)
            entry["avoid_brief_count"] = len(merged_briefs)
            logger.info(
                "story_job.story_index_refreshed",
                attempt=attempt,
                briefs=len(merged_briefs),
            )
            directive = await _claim_directive(firestore, empire_id)
            state = await generator.generate(
                empire_id=empire_id,
                target_age=target_age,
                genre_tags=genre_tags,
                target_page_count=page_count,
                avoid_story_briefs=merged_briefs,
                premise_directive=directive,
            )
            artifact_uri = writer.save_story_state(attempt, state)
            entry.update(
                {
                    "story_id": state.get("story_id"),
                    "title": state.get("title"),
                    "status": state.get("generation_status"),
                    "qa_score": state.get("qa_score"),
                    "qa_passed": state.get("qa_passed"),
                    "revision_count": state.get("revision_count", 0),
                    "error": state.get("error"),
                    "artifact_uri": artifact_uri,
                    "finished_at": datetime.now(UTC).isoformat(),
                }
            )
            if state.get("generation_status") == "published":
                success += 1
                consecutive_failures = 0
                brief = _story_brief(state)
                if brief:
                    avoid_story_briefs.append(brief)
                logger.info(
                    "story_job.attempt_published",
                    attempt=attempt,
                    story_id=state.get("story_id"),
                    title=state.get("title"),
                    qa_score=state.get("qa_score"),
                )
            else:
                failed += 1
                consecutive_failures += 1
                logger.warning(
                    "story_job.attempt_failed",
                    attempt=attempt,
                    title=state.get("title"),
                    error=state.get("error"),
                )
        except Exception as e:
            failed += 1
            consecutive_failures += 1
            entry.update(
                {
                    "status": "exception",
                    "error": str(e),
                    "traceback": traceback.format_exc(),
                    "finished_at": datetime.now(UTC).isoformat(),
                }
            )
            logger.exception(
                "story_job.attempt_exception", attempt=attempt, error=str(e)
            )

        manifest["success"] = success
        manifest["failed"] = failed
        manifest["attempts"].append(entry)
        manifest["latest_published_count"] = await _published_count(
            firestore, empire_id
        )
        manifest_uri = writer.save_manifest(manifest)
        logger.info("story_job.manifest_saved", uri=manifest_uri)

        if consecutive_failures >= max_consecutive_failures:
            manifest["status"] = "stopped_consecutive_failures"
            logger.error(
                "story_job.stopping_consecutive_failures",
                consecutive_failures=consecutive_failures,
            )
            break

    if manifest.get("status") == "running":
        manifest["status"] = (
            "complete" if success >= desired_new_successes else "incomplete"
        )
    manifest["finished_at"] = datetime.now(UTC).isoformat()
    manifest["elapsed_minutes"] = round((time.monotonic() - start) / 60, 2)
    manifest["success"] = success
    manifest["failed"] = failed
    manifest["final_published_count"] = await _published_count(firestore, empire_id)
    final_manifest_uri = writer.save_manifest(manifest)
    logger.info(
        "story_job.done",
        status=manifest["status"],
        success=success,
        failed=failed,
        final_published_count=manifest["final_published_count"],
        manifest_uri=final_manifest_uri,
    )

    # Return non-zero only for infrastructure-level failure signals. Ordinary
    # story-level failures are already recorded and the job may still complete.
    return 1 if manifest["status"] in {"stopped_consecutive_failures"} else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
