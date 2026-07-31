#!/usr/bin/env python3
"""Verify published story image metadata and public image responses."""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

import httpx


EXPECTED_PAGES = {1, 3, 6}


async def verify_image(client: httpx.AsyncClient, url: str) -> tuple[str, int]:
    response = await client.get(url)
    response.raise_for_status()
    content_type = response.headers.get("content-type", "").split(";", 1)[0]
    if content_type not in {"image/png", "image/jpeg"}:
        raise ValueError(f"Unexpected content type for {url}: {content_type!r}")
    size = len(response.content)
    if size < 100_000:
        raise ValueError(f"Undersized image response for {url}: {size} bytes")
    return content_type, size


async def run(metadata_path: Path, expected_story_count: int) -> None:
    payload = json.loads(metadata_path.read_text(encoding="utf-8"))
    stories = payload.get("items", [])
    if payload.get("total") != expected_story_count or len(stories) != expected_story_count:
        raise ValueError(
            f"Expected {expected_story_count} stories, got total={payload.get('total')} "
            f"and items={len(stories)}"
        )

    urls: list[str] = []
    for story in stories:
        if story.get("generationStatus") != "published":
            raise ValueError(f"Story is not published: {story.get('id')}")
        image_pages = {
            int(page["number"]): page["imageUrl"]
            for page in story.get("pages", [])
            if page.get("imageUrl")
        }
        if set(image_pages) != EXPECTED_PAGES:
            raise ValueError(
                f"Unexpected image pages for {story.get('id')}: {sorted(image_pages)}"
            )
        if story.get("coverImageUrl") != image_pages[1]:
            raise ValueError(f"Cover does not match page 1 for {story.get('id')}")
        urls.extend(image_pages.values())

    if len(urls) != expected_story_count * len(EXPECTED_PAGES):
        raise ValueError(f"Expected 60 image URLs, got {len(urls)}")
    if len(set(urls)) != len(urls):
        raise ValueError("Published image URLs are not unique")

    limits = httpx.Limits(max_connections=10, max_keepalive_connections=10)
    timeout = httpx.Timeout(60.0)
    async with httpx.AsyncClient(limits=limits, timeout=timeout, follow_redirects=True) as client:
        results = await asyncio.gather(*(verify_image(client, url) for url in urls))

    content_types = sorted({content_type for content_type, _size in results})
    sizes = [size for _content_type, size in results]
    print(
        f"Verified {len(stories)} published stories and {len(urls)} unique images; "
        f"content_types={content_types}, min_bytes={min(sizes)}, max_bytes={max(sizes)}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("--expected-stories", type=int, default=20)
    args = parser.parse_args()
    asyncio.run(run(args.metadata, args.expected_stories))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
