#!/usr/bin/env python3
"""Validate a planned story-image manifest before generation or publishing."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_PROMPT_MARKERS = (
    "cartooned 2D",
    "Vijayanagara",
    "Portrait 3:4",
    "photorealism",
    "modern objects",
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--expected-stories", type=int, default=20)
    parser.add_argument("--images-per-story", type=int, default=3)
    parser.add_argument("--require-images", action="store_true")
    args = parser.parse_args()

    entries = json.loads(args.manifest.read_text(encoding="utf-8"))
    expected_total = args.expected_stories * args.images_per_story
    if not isinstance(entries, list) or len(entries) != expected_total:
        raise ValueError(f"Expected {expected_total} entries, found {len(entries)}")

    sources: dict[str, dict[str, object]] = {}
    for path in args.sources.glob("*.json"):
        if path.name == "index.json":
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        sources[str(data["story_id"])] = data
    if len(sources) != args.expected_stories:
        raise ValueError(
            f"Expected {args.expected_stories} source stories, found {len(sources)}"
        )

    by_story: dict[str, list[dict[str, object]]] = defaultdict(list)
    files: set[str] = set()
    compositions: list[str] = []
    for entry in entries:
        story_id = str(entry["story_id"])
        source = sources.get(story_id)
        if source is None:
            raise ValueError(f"Unknown story_id: {story_id}")
        if entry["title"] != source["title"]:
            raise ValueError(f"Title mismatch for {story_id}")
        page_number = int(entry["page_number"])
        valid_pages = {int(page["number"]) for page in source["pages"]}
        if page_number not in valid_pages:
            raise ValueError(f"Invalid page {page_number} for {story_id}")
        file_value = str(entry["file"])
        if file_value in files:
            raise ValueError(f"Duplicate file path: {file_value}")
        files.add(file_value)
        prompt = str(entry["prompt"])
        missing = [marker for marker in REQUIRED_PROMPT_MARKERS if marker not in prompt]
        if missing:
            raise ValueError(f"Prompt markers missing for {story_id} p{page_number}: {missing}")
        if len(str(entry["alt_text"])) > 220:
            raise ValueError(f"Alt text exceeds 220 chars: {story_id} p{page_number}")
        if args.require_images:
            image_path = Path(file_value)
            if not image_path.is_absolute():
                image_path = ROOT / image_path
            if not image_path.is_file() or image_path.stat().st_size < 100_000:
                raise ValueError(f"Missing or undersized image: {image_path}")
        by_story[story_id].append(entry)
        compositions.append(str(entry["composition"]).strip())

    if len(by_story) != args.expected_stories:
        raise ValueError(f"Expected {args.expected_stories} covered stories")
    for story_id, story_entries in by_story.items():
        slots = {int(entry["selection_slot"]) for entry in story_entries}
        pages = {int(entry["page_number"]) for entry in story_entries}
        identities = {str(entry["visual_identity"]).strip() for entry in story_entries}
        if slots != set(range(1, args.images_per_story + 1)):
            raise ValueError(f"Invalid slots for {story_id}: {sorted(slots)}")
        if len(pages) != args.images_per_story:
            raise ValueError(f"Pages are not distinct for {story_id}")
        if len(identities) != 1 or not next(iter(identities)):
            raise ValueError(f"Visual identity must be stable for {story_id}")

    adjacent_repeats = sum(
        left == right for left, right in zip(compositions, compositions[1:])
    )
    counts = Counter(compositions)
    print(
        json.dumps(
            {
                "entries": len(entries),
                "stories": len(by_story),
                "unique_pages": len(files),
                "composition_types": len(counts),
                "max_composition_reuse": max(counts.values(), default=0),
                "adjacent_composition_repeats": adjacent_repeats,
                "images_required": args.require_images,
            },
            indent=2,
        )
    )
    if adjacent_repeats:
        raise ValueError("Adjacent manifest entries repeat the same composition")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
