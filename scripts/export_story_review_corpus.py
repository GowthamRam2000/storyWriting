#!/usr/bin/env python
"""Export complete published stories into compact files for literary review."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.config import get_settings  # noqa: E402
from app.services.firestore import LIVE_STORY_STATUSES, FirestoreService  # noqa: E402


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "story"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / ".review" / "published-stories",
    )
    parser.add_argument("--empire", action="append", default=[])
    args = parser.parse_args()

    settings = get_settings()
    firestore = FirestoreService(settings)
    selected_empires = set(args.empire)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    docs = firestore.db.collection("stories").stream()
    manifest: list[dict[str, object]] = []
    empire_counts: Counter[str] = Counter()

    for doc in docs:
        data = doc.to_dict() or {}
        status = str(
            data.get("generation_status") or data.get("generationStatus") or ""
        ).strip()
        empire_id = str(data.get("empire_id") or data.get("empireId") or "unknown")
        if status not in LIVE_STORY_STATUSES:
            continue
        if selected_empires and empire_id not in selected_empires:
            continue

        title = str(data.get("title") or doc.id)
        pages = [page for page in data.get("pages", []) if isinstance(page, dict)]
        story_dir = output / _slug(empire_id)
        story_dir.mkdir(parents=True, exist_ok=True)
        path = story_dir / f"{_slug(title)}--{doc.id}.md"

        sections = [
            f"# {title}",
            f"Story ID: {doc.id}",
            f"Empire: {empire_id}",
            f"Target age: {data.get('target_age', data.get('targetAge', 'unknown'))}",
            f"Summary: {data.get('summary', '')}",
        ]
        total_words = 0
        for index, page in enumerate(pages, start=1):
            content = str(page.get("content") or "").strip()
            total_words += len(content.split())
            page_number = page.get("number", index)
            sections.extend([f"## Page {page_number}", content])
        path.write_text("\n\n".join(sections).strip() + "\n", encoding="utf-8")

        manifest.append(
            {
                "story_id": doc.id,
                "empire_id": empire_id,
                "title": title,
                "pages": len(pages),
                "words": total_words,
                "file": str(path),
            }
        )
        empire_counts[empire_id] += 1

    manifest.sort(key=lambda item: (str(item["empire_id"]), str(item["title"])))
    (output / "manifest.json").write_text(
        json.dumps(
            {
                "total": len(manifest),
                "by_empire": dict(sorted(empire_counts.items())),
                "stories": manifest,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Exported {len(manifest)} complete stories to {output}")
    for empire_id, count in sorted(empire_counts.items()):
        print(f"{empire_id}: {count}")


if __name__ == "__main__":
    main()
