#!/usr/bin/env python3
"""Download published story illustrations with their full page context."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from app.config import get_settings  # noqa: E402
from app.jobs.backfill_story_images import _list_empire_stories, _selected_pages  # noqa: E402
from app.services.firestore import FirestoreService  # noqa: E402
from app.services.storage import StorageService  # noqa: E402


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "story"


async def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--empires",
        default="chola-empire,pandya-dynasty,chera-dynasty",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / ".review" / "story-images",
    )
    parser.add_argument("--stories-per-packet", type=int, default=5)
    args = parser.parse_args()

    settings = get_settings()
    firestore = FirestoreService(settings)
    storage = StorageService(settings)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    all_packets: list[dict[str, object]] = []

    for empire_id in [item.strip() for item in args.empires.split(",") if item.strip()]:
        stories = await _list_empire_stories(firestore, empire_id, 200)
        stories = sorted(
            (story for story in stories if story.generation_status == "published"),
            key=lambda story: story.title,
        )
        for packet_number, start in enumerate(
            range(0, len(stories), args.stories_per_packet), start=1
        ):
            packet_dir = output / empire_id / f"packet-{packet_number:02d}"
            packet_dir.mkdir(parents=True, exist_ok=True)
            entries: list[dict[str, object]] = []
            for story in stories[start : start + args.stories_per_packet]:
                for page in _selected_pages(story):
                    blob_name = storage.image_blob_name(empire_id, story.id, page.number)
                    image_bytes, content_type = await storage.download_blob(blob_name)
                    filename = (
                        f"{_slug(story.title)}--{story.id}--page-{page.number}.jpg"
                    )
                    image_path = packet_dir / filename
                    image_path.write_bytes(image_bytes)
                    entries.append(
                        {
                            "empire_id": empire_id,
                            "story_id": story.id,
                            "title": story.title,
                            "page": page.number,
                            "file": str(image_path),
                            "blob_name": blob_name,
                            "content_type": content_type,
                            "page_text": page.content,
                            "image_prompt": page.image_prompt or "",
                            "image_description": page.image_description or "",
                        }
                    )
            manifest_path = packet_dir / "manifest.json"
            manifest_path.write_text(
                json.dumps(entries, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            all_packets.append(
                {
                    "empire_id": empire_id,
                    "packet": packet_number,
                    "stories": len(stories[start : start + args.stories_per_packet]),
                    "images": len(entries),
                    "manifest": str(manifest_path),
                }
            )
            print(f"{empire_id} packet {packet_number}: {len(entries)} images")

    (output / "packets.json").write_text(
        json.dumps(all_packets, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Exported {sum(int(packet['images']) for packet in all_packets)} images")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
