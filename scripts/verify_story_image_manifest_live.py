#!/usr/bin/env python3
"""Verify a manifest against exported live metadata and public image responses."""

from __future__ import annotations

import argparse
import asyncio
import json
from collections import defaultdict
from pathlib import Path

import httpx


async def _fetch_image(
    client: httpx.AsyncClient, url: str
) -> tuple[str, int]:
    response = await client.get(url)
    response.raise_for_status()
    content_type = response.headers.get("content-type", "").split(";", 1)[0]
    if content_type not in {"image/png", "image/jpeg"}:
        raise ValueError(f"Unexpected content type {content_type!r}: {url}")
    size = len(response.content)
    if size < 100_000:
        raise ValueError(f"Undersized live image ({size} bytes): {url}")
    return content_type, size


async def run(
    manifest_path: Path,
    live_dir: Path,
    *,
    expected_stories: int,
    images_per_story: int,
    expected_images: int = 0,
    min_images_per_story: int = 1,
    max_images_per_story: int = 0,
) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    live: dict[str, dict[str, object]] = {}
    for path in live_dir.glob("*.json"):
        if path.name == "index.json":
            continue
        story = json.loads(path.read_text(encoding="utf-8"))
        live[str(story["story_id"])] = story

    by_story: dict[str, list[dict[str, object]]] = defaultdict(list)
    for entry in manifest:
        by_story[str(entry["story_id"])].append(entry)
    if len(by_story) != expected_stories:
        raise ValueError(
            f"Expected {expected_stories} stories, found {len(by_story)}"
        )
    for story_id, entries in by_story.items():
        if images_per_story > 0 and len(entries) != images_per_story:
            raise ValueError(
                f"Expected {images_per_story} images for {story_id}, found {len(entries)}"
            )
        if images_per_story == 0 and len(entries) < min_images_per_story:
            raise ValueError(
                f"Expected at least {min_images_per_story} images for {story_id}, "
                f"found {len(entries)}"
            )
        if (
            images_per_story == 0
            and max_images_per_story > 0
            and len(entries) > max_images_per_story
        ):
            raise ValueError(
                f"Expected at most {max_images_per_story} images for {story_id}, "
                f"found {len(entries)}"
            )
    if set(by_story) != set(live):
        raise ValueError("Manifest and live story IDs differ")

    urls: list[str] = []
    for story_id, entries in by_story.items():
        story = live[story_id]
        pages = {int(page["number"]): page for page in story["pages"]}
        selected_urls: list[tuple[int, str]] = []
        for entry in entries:
            page_number = int(entry["page_number"])
            page = pages[page_number]
            expected = {
                "image_prompt": str(entry["prompt"]),
                "image_alt_text": str(entry["alt_text"]),
                "image_description": str(entry["description"]),
            }
            for field, value in expected.items():
                if page.get(field, "") != value:
                    raise ValueError(
                        f"Live {field} mismatch: {story_id} page {page_number}"
                    )
            url = str(page.get("image_url") or "")
            if not url:
                raise ValueError(f"Missing live URL: {story_id} page {page_number}")
            selected_urls.append((page_number, url))
            urls.append(url)

        image_pages = {
            int(number) for number, page in pages.items() if page.get("image_url")
        }
        selected_pages = {int(entry["page_number"]) for entry in entries}
        if image_pages != selected_pages:
            raise ValueError(f"Unexpected live image pages for {story_id}")
        expected_cover = min(selected_urls)[1]
        if story.get("cover_image_url") != expected_cover:
            raise ValueError(f"Cover mismatch for {story_id}")

    expected_total = (
        expected_stories * images_per_story
        if images_per_story > 0
        else expected_images
    )
    if expected_total < 1:
        raise ValueError(
            "Set --images-per-story or a positive --expected-images value"
        )
    if len(urls) != expected_total or len(set(urls)) != expected_total:
        raise ValueError(
            f"Expected {expected_total} unique live URLs, found {len(set(urls))}"
        )

    limits = httpx.Limits(max_connections=8, max_keepalive_connections=8)
    timeout = httpx.Timeout(90.0)
    async with httpx.AsyncClient(
        limits=limits, timeout=timeout, follow_redirects=True
    ) as client:
        results = await asyncio.gather(*(_fetch_image(client, url) for url in urls))

    sizes = [size for _content_type, size in results]
    print(
        json.dumps(
            {
                "stories": len(live),
                "manifest_entries": len(manifest),
                "unique_live_urls": len(set(urls)),
                "content_types": sorted({kind for kind, _size in results}),
                "min_live_bytes": min(sizes),
                "max_live_bytes": max(sizes),
            },
            indent=2,
        )
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--live-dir", type=Path, required=True)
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
    args = parser.parse_args()
    asyncio.run(
        run(
            args.manifest,
            args.live_dir,
            expected_stories=args.expected_stories,
            images_per_story=args.images_per_story,
            expected_images=args.expected_images,
            min_images_per_story=args.min_images_per_story,
            max_images_per_story=args.max_images_per_story,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
