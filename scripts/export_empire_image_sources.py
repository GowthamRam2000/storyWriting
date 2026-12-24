#!/usr/bin/env python3
"""Export authoritative published story text and image coverage for planning."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.config import get_settings  # noqa: E402
from app.jobs.backfill_story_images import _list_empire_stories  # noqa: E402
from app.services.firestore import FirestoreService  # noqa: E402


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "story"


async def run(empire_id: str, output: Path) -> None:
    firestore = FirestoreService(get_settings())
    stories = await _list_empire_stories(firestore, empire_id, 200)
    output.mkdir(parents=True, exist_ok=True)
    index: list[dict[str, object]] = []

    for position, story in enumerate(stories, start=1):
        pages = [
            {
                "number": page.number,
                "content": page.content,
                "has_image": bool(page.image_url),
                "image_url": page.image_url or "",
                "image_prompt": page.image_prompt or "",
                "image_alt_text": page.image_alt_text or "",
                "image_description": page.image_description or "",
            }
            for page in sorted(story.pages, key=lambda item: item.number)
        ]
        payload = {
            "empire_id": story.empire_id,
            "story_id": story.id,
            "title": story.title,
            "subtitle": story.subtitle,
            "summary": story.summary,
            "target_age": story.target_age,
            "page_count": len(pages),
            "cover_image_url": story.cover_image_url or "",
            "pages": pages,
        }
        filename = f"{position:02d}-{_slug(story.title)}--{story.id}.json"
        (output / filename).write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        index.append(
            {
                "position": position,
                "story_id": story.id,
                "title": story.title,
                "page_count": len(pages),
                "pages_with_images": [
                    page["number"] for page in pages if page["has_image"]
                ],
                "file": filename,
            }
        )

    (output / "index.json").write_text(
        json.dumps(index, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "empire_id": empire_id,
                "published_stories": len(stories),
                "stories_with_any_image": sum(
                    bool(item["pages_with_images"]) for item in index
                ),
                "existing_page_images": sum(
                    len(item["pages_with_images"]) for item in index
                ),
                "output": str(output),
            },
            indent=2,
        )
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--empire", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    asyncio.run(run(args.empire, args.output.resolve()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
