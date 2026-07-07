"""Batch-generate stories for an empire.

Usage:
    python -m scripts.batch_generate --empire chola-empire --count 5
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.pipeline.generator import StoryGenerator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate stories with the LangGraph pipeline."
    )
    parser.add_argument("--empire", required=True, help="Empire id, e.g. chola-empire")
    parser.add_argument(
        "--count", type=int, default=1, help="Number of stories to generate"
    )
    parser.add_argument("--target-age", type=int, default=14, help="Target reader age")
    parser.add_argument(
        "--page-count",
        type=int,
        default=None,
        help="Preferred page count; the outline may choose another count within the configured range",
    )
    return parser.parse_args()


async def main() -> int:
    args = parse_args()
    generator = StoryGenerator()
    results: list[dict[str, object]] = []
    avoid_story_briefs: list[str] = []
    for index in range(args.count):
        state = await generator.generate(
            empire_id=args.empire,
            target_age=args.target_age,
            genre_tags=["historical fiction", "adventure"],
            target_page_count=args.page_count,
            avoid_story_briefs=avoid_story_briefs,
        )
        result = {
            "index": index + 1,
            "story_id": state.get("story_id"),
            "title": state.get("title"),
            "status": state.get("generation_status"),
            "qa_score": state.get("qa_score"),
            "image_qa_score": state.get("image_qa_score"),
            "error": state.get("error"),
        }
        results.append(result)
        if state.get("title") and state.get("summary"):
            avoid_story_briefs.append(
                f"{state.get('title')} — {state.get('subtitle', '')}. {state.get('summary')}"
            )
        print(json.dumps(result, ensure_ascii=False))
    failed = [item for item in results if item["status"] != "completed"]
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
