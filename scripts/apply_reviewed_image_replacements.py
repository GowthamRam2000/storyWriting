#!/usr/bin/env python3
"""Safely apply pre-reviewed story image replacements.

The manifest is a JSON array containing ``empire_id``, ``story_id``, ``page``,
and ``file``. The command is dry-run by default; pass ``--apply`` to back up
the current GCS objects, upload the replacements, and update Firestore.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from firebase_admin import firestore as firebase_firestore

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.config import get_settings  # noqa: E402
from app.services.firestore import FirestoreService  # noqa: E402
from app.services.storage import StorageService  # noqa: E402


def _load_manifest(path: Path) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not raw:
        raise ValueError("Replacement manifest must be a non-empty JSON array")

    entries: list[dict[str, Any]] = []
    seen: set[tuple[str, int]] = set()
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("Each replacement entry must be an object")
        entry = {
            "empire_id": str(item["empire_id"]).strip(),
            "story_id": str(item["story_id"]).strip(),
            "page": int(item["page"]),
            "file": str(item["file"]).strip(),
        }
        key = (entry["story_id"], entry["page"])
        if key in seen:
            raise ValueError(f"Duplicate replacement entry: {key}")
        if not entry["empire_id"] or not entry["story_id"] or entry["page"] < 1:
            raise ValueError(f"Invalid replacement entry: {entry}")
        image_path = Path(entry["file"])
        if not image_path.is_absolute():
            image_path = PROJECT_ROOT / image_path
        if not image_path.is_file():
            raise FileNotFoundError(image_path)
        entry["file"] = str(image_path)
        entries.append(entry)
        seen.add(key)
    return entries


async def _apply_story_entries(
    *,
    firestore: FirestoreService,
    storage: StorageService,
    story_id: str,
    entries: list[dict[str, Any]],
    backup_prefix: str,
    version: str,
    apply: bool,
) -> int:
    story = await firestore.get_story(story_id)
    if story is None:
        raise ValueError(f"Story not found: {story_id}")

    pages = {page.number: page for page in story.pages}
    for entry in entries:
        if story.empire_id != entry["empire_id"]:
            raise ValueError(
                f"Empire mismatch for {story_id}: {story.empire_id} != "
                f"{entry['empire_id']}"
            )
        if entry["page"] not in pages:
            raise ValueError(f"Page {entry['page']} not found in story {story_id}")

    if not apply:
        for entry in entries:
            print(
                f"DRY RUN {story.title!r} page {entry['page']}: "
                f"{entry['file']}"
            )
        return len(entries)

    for entry in entries:
        page_number = entry["page"]
        blob_name = storage.image_blob_name(
            entry["empire_id"], story_id, page_number
        )
        source_blob = storage.bucket.blob(blob_name)
        if source_blob.exists(storage.client):
            backup_name = f"{backup_prefix}/{blob_name}"
            storage.bucket.copy_blob(source_blob, storage.bucket, backup_name)
        else:
            raise FileNotFoundError(f"Existing GCS image is missing: {blob_name}")

        image_path = Path(entry["file"])
        image_url = await storage.upload_image(
            image_path.read_bytes(),
            entry["empire_id"],
            story_id,
            page_number,
            content_type="image/jpeg",
        )
        separator = "&" if "?" in image_url else "?"
        pages[page_number].image_url = f"{image_url}{separator}v={version}"
        pages[page_number].image_alt_text = (
            pages[page_number].image_alt_text
            or f"Storybook illustration for page {page_number}"
        )

    ordered_pages = [pages[page.number] for page in story.pages]
    cover_image_url = next(
        (page.image_url for page in ordered_pages if page.image_url), None
    )
    await firestore.update_story(
        story_id,
        {
            "pages": [page.to_firestore() for page in ordered_pages],
            "cover_image_url": cover_image_url,
            "updated_at": firebase_firestore.SERVER_TIMESTAMP,
            "image_review_updated_at": firebase_firestore.SERVER_TIMESTAMP,
        },
    )
    print(f"UPDATED {story.title!r}: {len(entries)} page image(s)")
    return len(entries)


async def main() -> int:
    parser = argparse.ArgumentParser(
        description="Apply pre-reviewed story image replacements"
    )
    parser.add_argument("manifest", type=Path)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Back up, upload, and update Firestore (default is dry-run)",
    )
    args = parser.parse_args()

    entries = _load_manifest(args.manifest)
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for entry in entries:
        grouped[entry["story_id"]].append(entry)

    settings = get_settings()
    firestore = FirestoreService(settings)
    storage = StorageService(settings)
    now = datetime.now(UTC)
    version = now.strftime("%Y%m%d%H%M%S")
    backup_prefix = f"image-review-backups/{version}"

    total = 0
    for story_id, story_entries in grouped.items():
        total += await _apply_story_entries(
            firestore=firestore,
            storage=storage,
            story_id=story_id,
            entries=story_entries,
            backup_prefix=backup_prefix,
            version=version,
            apply=args.apply,
        )

    action = "Applied" if args.apply else "Validated"
    print(f"{action} {total} replacement(s).")
    if args.apply:
        print(f"Original GCS objects backed up under: {backup_prefix}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
