from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv

from app.config import get_settings
from app.services.firestore import FirestoreService


def check_url(url: str) -> dict[str, object]:
    try:
        request = Request(url, headers={"User-Agent": "PublishedImageAudit/1.0"})
        with urlopen(request, timeout=30) as response:
            body = response.read()
            return {
                "ok": response.status == 200
                and str(response.headers.get("Content-Type", "")).startswith("image/")
                and len(body) >= 100_000,
                "status": response.status,
                "content_type": response.headers.get("Content-Type"),
                "bytes": len(body),
            }
    except HTTPError as exc:
        return {"ok": False, "status": exc.code, "error": str(exc)}
    except (URLError, TimeoutError) as exc:
        return {"ok": False, "error": str(exc)}


async def main(empire_id: str, output: Path) -> None:
    load_dotenv(Path.cwd() / ".env")
    if os.getenv("GOOGLE_CLOUD_AUTH_MODE", "").strip().lower() == "adc":
        os.environ.pop("GOOGLE_APPLICATION_CREDENTIALS", None)
    firestore = FirestoreService(get_settings())
    stories, total = await firestore.list_stories_by_empire(empire_id, limit=100)
    rows: list[dict[str, object]] = []
    for story in stories:
        image_pages = [page for page in story.pages if page.image_url]
        missing_pages = [page.number for page in story.pages if not page.image_url]
        urls: dict[str, dict[str, object]] = {}
        candidates = [
            *(str(page.image_url) for page in image_pages if page.image_url),
            *([str(story.cover_image_url)] if story.cover_image_url else []),
        ]
        for url in dict.fromkeys(candidates):
            urls[url] = check_url(url)
        broken = [url for url, result in urls.items() if not result["ok"]]
        classification = "healthy"
        if not image_pages:
            classification = "empty"
        elif broken:
            classification = "broken_url"
        elif len(image_pages) < 3 or not story.cover_image_url:
            classification = "partial"
        row = {
            "story_id": story.id,
            "title": story.title,
            "page_count": len(story.pages),
            "image_page_count": len(image_pages),
            "image_pages": [page.number for page in image_pages],
            "missing_pages": missing_pages,
            "cover_present": bool(story.cover_image_url),
            "classification": classification,
            "broken_urls": broken,
            "url_checks": urls,
        }
        rows.append(row)
        print(
            f"{classification.upper():10} {story.id}: "
            f"{len(image_pages)}/{len(story.pages)} page images",
            flush=True,
        )
    report = {
        "empire_id": empire_id,
        "published_story_count": total,
        "returned_story_count": len(stories),
        "summary": {
            label: sum(row["classification"] == label for row in rows)
            for label in ("healthy", "empty", "partial", "broken_url")
        },
        "stories": rows,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in report if k != "stories"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("empire_id")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    asyncio.run(main(args.empire_id, args.output))
