#!/usr/bin/env python3
"""Atomically attach newly generated images to existing published stories.

The command is dry-run by default. It refuses to overwrite an existing page image
or GCS blob. With ``--apply``, all images are uploaded before a single Firestore
batch updates story page metadata; uploaded blobs are removed if the batch fails.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from firebase_admin import firestore as admin_firestore


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.config import get_settings  # noqa: E402
from app.services.firestore import FirestoreService  # noqa: E402
from app.services.storage import StorageService  # noqa: E402


CONTENT_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}


def load_manifest(
    path: Path,
    *,
    expected_stories: int,
    images_per_story: int,
    expected_images: int = 0,
    min_images_per_story: int = 1,
    max_images_per_story: int = 0,
) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    expected_total = (
        expected_stories * images_per_story
        if images_per_story > 0
        else expected_images
    )
    if expected_total < 1:
        raise ValueError(
            "Set --images-per-story or a positive --expected-images value"
        )
    if not isinstance(raw, list) or len(raw) != expected_total:
        raise ValueError(f"Manifest must contain exactly {expected_total} image entries")

    entries: list[dict[str, Any]] = []
    seen: set[tuple[str, int]] = set()
    stories: dict[str, set[int]] = defaultdict(set)
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("Every manifest entry must be an object")
        entry = {
            "story_id": str(item["story_id"]).strip(),
            "page_number": int(item["page_number"]),
            "file": str(item["file"]).strip(),
            "prompt": str(item["prompt"]).strip(),
            "alt_text": str(item["alt_text"]).strip(),
            "description": str(item["description"]).strip(),
        }
        key = (entry["story_id"], entry["page_number"])
        if key in seen:
            raise ValueError(f"Duplicate image entry: {key}")
        if entry["page_number"] < 1:
            raise ValueError(f"Invalid target page: {key}")
        image_path = Path(entry["file"])
        if not image_path.is_absolute():
            image_path = ROOT / image_path
        if not image_path.is_file() or image_path.stat().st_size < 100_000:
            raise ValueError(f"Missing or undersized image: {image_path}")
        if image_path.suffix.lower() not in CONTENT_TYPES:
            raise ValueError(f"Unsupported image format: {image_path}")
        signature = image_path.read_bytes()[:8]
        if image_path.suffix.lower() == ".png" and signature != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"Invalid PNG signature: {image_path}")
        entry["file"] = str(image_path)
        entry["content_type"] = CONTENT_TYPES[image_path.suffix.lower()]
        entries.append(entry)
        stories[entry["story_id"]].add(entry["page_number"])
        seen.add(key)

    if len(stories) != expected_stories:
        raise ValueError(
            f"Manifest must cover {expected_stories} stories, found {len(stories)}"
        )
    for story_id, pages in stories.items():
        if images_per_story > 0 and len(pages) != images_per_story:
            raise ValueError(
                f"{story_id} must contain {images_per_story} distinct pages"
            )
        if images_per_story == 0 and len(pages) < min_images_per_story:
            raise ValueError(
                f"{story_id} must contain at least {min_images_per_story} distinct pages"
            )
        if (
            images_per_story == 0
            and max_images_per_story > 0
            and len(pages) > max_images_per_story
        ):
            raise ValueError(
                f"{story_id} must contain at most {max_images_per_story} distinct pages"
            )
    return entries


async def run(
    manifest_path: Path,
    *,
    empire_id: str,
    expected_stories: int,
    images_per_story: int,
    expected_images: int,
    min_images_per_story: int,
    max_images_per_story: int,
    resume_existing_blobs: bool,
    apply: bool,
) -> None:
    entries = load_manifest(
        manifest_path,
        expected_stories=expected_stories,
        images_per_story=images_per_story,
        expected_images=expected_images,
        min_images_per_story=min_images_per_story,
        max_images_per_story=max_images_per_story,
    )
    settings = get_settings()
    firestore = FirestoreService(settings)
    storage = StorageService(settings)
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for entry in entries:
        grouped[entry["story_id"]].append(entry)

    stories: dict[str, Any] = {}
    for story_id, story_entries in grouped.items():
        story = await firestore.get_story(story_id)
        if story is None:
            raise ValueError(f"Story not found: {story_id}")
        if story.empire_id != empire_id:
            raise ValueError(f"Wrong empire for {story_id}: {story.empire_id}")
        if story.generation_status != "published":
            raise ValueError(f"Story is not published: {story_id}")
        pages = {page.number: page for page in story.pages}
        for entry in story_entries:
            page = pages.get(entry["page_number"])
            if page is None:
                raise ValueError(
                    f"Missing page {entry['page_number']} in {story_id}"
                )
            if page.image_url:
                raise ValueError(
                    f"Refusing to overwrite page image: {story_id} page {page.number}"
                )
            blob_name = storage.image_blob_name(
                story.empire_id, story_id, page.number
            )
            if await storage.blob_exists(blob_name) and not resume_existing_blobs:
                raise ValueError(f"Refusing to overwrite GCS blob: {blob_name}")
        stories[story_id] = story

    print(
        f"Validated {len(entries)} images for {len(stories)} published {empire_id} stories."
    )
    if not apply:
        print("Dry run complete; pass --apply to upload and update Firestore.")
        return

    uploaded: list[str] = []
    try:
        for index, entry in enumerate(entries, start=1):
            story = stories[entry["story_id"]]
            blob_name = storage.image_blob_name(
                story.empire_id, story.id, entry["page_number"]
            )
            if resume_existing_blobs and await storage.blob_exists(blob_name):
                print(
                    f"Reused {index}/{len(entries)}: "
                    f"{story.id} page {entry['page_number']}"
                )
                continue
            image_bytes = Path(entry["file"]).read_bytes()
            await storage.upload_image(
                image_bytes,
                story.empire_id,
                story.id,
                entry["page_number"],
                content_type=entry["content_type"],
            )
            uploaded.append(
                storage.image_blob_name(
                    story.empire_id, story.id, entry["page_number"]
                )
            )
            print(f"Uploaded {index}/{len(entries)}: {story.id} page {entry['page_number']}")

        batch = firestore.db.batch()
        for story_id, story_entries in grouped.items():
            story = stories[story_id]
            page_map = {page.number: page for page in story.pages}
            for entry in story_entries:
                page = page_map[entry["page_number"]]
                blob_name = storage.image_blob_name(
                    story.empire_id, story.id, page.number
                )
                page.image_url = storage.proxy_url_for_blob(blob_name)
                page.image_prompt = entry["prompt"]
                page.image_alt_text = entry["alt_text"]
                page.image_description = entry["description"]
                page.image_placement = "full-bleed"
            ordered_pages = [page_map[page.number] for page in story.pages]
            cover_page_number = min(
                entry["page_number"] for entry in story_entries
            )
            batch.update(
                firestore.db.collection("stories").document(story_id),
                {
                    "pages": [page.to_firestore() for page in ordered_pages],
                    "cover_image_url": page_map[cover_page_number].image_url,
                    "updated_at": admin_firestore.SERVER_TIMESTAMP,
                    "image_review_updated_at": admin_firestore.SERVER_TIMESTAMP,
                },
            )
        batch.commit()
    except Exception:
        for blob_name in reversed(uploaded):
            try:
                await storage.delete_image(blob_name)
            except Exception as cleanup_error:
                print(f"Rollback failed for {blob_name}: {cleanup_error}")
        raise

    print(
        f"Published exactly {len(entries)} {empire_id} images "
        f"across {len(stories)} stories."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--empire", required=True)
    parser.add_argument("--expected-stories", type=int, default=20)
    parser.add_argument("--images-per-story", type=int, default=3)
    parser.add_argument(
        "--expected-images",
        type=int,
        default=0,
        help="Exact total when --images-per-story=0.",
    )
    parser.add_argument("--min-images-per-story", type=int, default=1)
    parser.add_argument(
        "--max-images-per-story",
        type=int,
        default=0,
        help="Maximum per story in variable mode; 0 disables the maximum.",
    )
    parser.add_argument(
        "--resume-existing-blobs",
        action="store_true",
        help="Reuse already-uploaded target blobs while still refusing page overwrites.",
    )
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    asyncio.run(
        run(
            args.manifest,
            empire_id=args.empire,
            expected_stories=args.expected_stories,
            images_per_story=args.images_per_story,
            expected_images=args.expected_images,
            min_images_per_story=args.min_images_per_story,
            max_images_per_story=args.max_images_per_story,
            resume_existing_blobs=args.resume_existing_blobs,
            apply=args.apply,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
