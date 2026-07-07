#!/usr/bin/env python
"""Compact inspection report for one generated story."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.config import get_settings  # noqa: E402
from app.pipeline.story_quality import (  # noqa: E402
    find_modern_voice_issues,
    find_repeated_phrases,
    find_youth_authority_reward,
)


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _pages_from_story(story: dict[str, Any]) -> list[dict[str, Any]]:
    pages = story.get("pages", [])
    if isinstance(pages, list):
        return [page for page in pages if isinstance(page, dict)]
    return []


def _latest_output_for_empire(empire_id: str) -> Path:
    candidates = sorted(
        (ROOT / "scripts" / "output").glob(f"*/{empire_id}/*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    if not candidates:
        raise SystemExit(f"No local output JSON found for {empire_id}")
    return candidates[0]


def _load_firestore_story(story_id: str) -> dict[str, Any]:
    from google.cloud import firestore  # noqa: PLC0415

    settings = get_settings()
    project = settings.firestore_project_id or settings.firebase_project_id
    db = firestore.Client(project=project, database=settings.firestore_database)
    snap = db.collection("stories").document(story_id).get()
    if not snap.exists:
        raise SystemExit(f"Story not found: {story_id}")
    return snap.to_dict() or {}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", type=Path)
    parser.add_argument("--empire")
    parser.add_argument("--story-id")
    parser.add_argument("--max-phrases", type=int, default=8)
    args = parser.parse_args()

    if args.file:
        story = _load_json(args.file)
        source = args.file
    elif args.story_id:
        story = _load_firestore_story(args.story_id)
        source = f"firestore:{args.story_id}"
    elif args.empire:
        source = _latest_output_for_empire(args.empire)
        story = _load_json(source)
    else:
        raise SystemExit("Pass --file, --story-id, or --empire")

    pages = _pages_from_story(story)
    full_text = "\n\n".join(str(page.get("content", "")) for page in pages)
    word_counts = [
        int(page.get("word_count") or len(str(page.get("content", "")).split()))
        for page in pages
    ]
    repeated = find_repeated_phrases(full_text)
    modern_voice = find_modern_voice_issues(full_text)
    youth = find_youth_authority_reward(full_text)
    image_count = sum(1 for page in pages if page.get("image_url") or page.get("imageUrl"))
    qa = story.get("qa_report") or story.get("qa") or {}

    print(f"Source: {source}")
    print(f"Title: {story.get('title', '')}")
    print(f"Empire: {story.get('empire_id', story.get('empireId', ''))}")
    print(f"Status: {story.get('generation_status', story.get('status', ''))}")
    print(f"Pages: {len(pages)}")
    print(f"Words: {sum(word_counts)} total; per page {word_counts}")
    if qa:
        print(f"QA: {json.dumps(qa, ensure_ascii=False)[:800]}")
    print(f"Images: {image_count}")
    if youth:
        print("Hard quality issues:")
        for issue in youth:
            print(f"- {issue}")
    if repeated:
        print("Repeated phrases:")
        for phrase, count in list(repeated.items())[: args.max_phrases]:
            print(f"- {count}x {phrase}")
    if modern_voice:
        print("Modern voice advisories:")
        for issue in modern_voice:
            print(f"- {issue}")
    if not youth and not repeated and not modern_voice:
        print("Quality scan: no hard youth-authority issues, repeated phrase clusters, or modern-voice advisories.")


if __name__ == "__main__":
    main()
