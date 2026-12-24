#!/usr/bin/env python3
# ruff: noqa: E402
"""Audit expected illustration pages against Firestore URLs and GCS blobs."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from app.config import get_settings
from app.jobs.backfill_story_images import _list_empire_stories, _selected_pages
from app.services.firestore import FirestoreService
from app.services.storage import StorageService


async def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--empires",
        default="chola-empire,pandya-dynasty,chera-dynasty,mughal-empire",
    )
    args = parser.parse_args()

    settings = get_settings()
    firestore = FirestoreService(settings)
    storage = StorageService(settings)
    report: dict[str, object] = {"empires": {}, "missing": []}

    for empire_id in [item.strip() for item in args.empires.split(",") if item.strip()]:
        stories = await _list_empire_stories(firestore, empire_id, 200)
        stories = [story for story in stories if story.generation_status == "published"]
        expected = 0
        healthy = 0
        stale_urls = 0
        for story in stories:
            for page in _selected_pages(story):
                expected += 1
                blob_name = storage.image_blob_name(empire_id, story.id, page.number)
                blob_exists = await storage.blob_exists(blob_name)
                has_url = bool(page.image_url)
                expected_url = storage.proxy_url_for_blob(blob_name)
                current_url = page.image_url == expected_url
                if has_url and blob_exists and current_url:
                    healthy += 1
                    continue
                if blob_exists and not current_url:
                    stale_urls += 1
                report["missing"].append(
                    {
                        "empire_id": empire_id,
                        "story_id": story.id,
                        "title": story.title,
                        "page": page.number,
                        "has_url": has_url,
                        "blob_exists": blob_exists,
                        "current_proxy_url": current_url,
                        "has_prompt": bool(page.image_prompt),
                    }
                )
        report["empires"][empire_id] = {
            "published_stories": len(stories),
            "expected_images": expected,
            "healthy_images": healthy,
            "stale_urls": stale_urls,
        }

    report["missing_count"] = len(report["missing"])
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
