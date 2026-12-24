#!/usr/bin/env python3
"""Rename characters inside exported story JSON, one map per story.

Renaming is per-story, not global: the same old name may belong to different
characters in different stories and must map to a different new name in each.

The map is JSON of the form::

    {"<story title>": {"OldName": "NewName", ...}, ...}

Usage:
  backend/.venv/bin/python scripts/rename_story_characters.py \
      --dir data/agent_stories/_chola_survivors --map renames.json --dry-run

Substitution deliberately does NOT use ``\\b`` on the left edge. Story text is
read from JSON where paragraph breaks survive as literal ``\\n``; a name
preceded by one sits after the word character ``n``, so there is no word
boundary there and an anchored pattern silently skips it.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

# Identifiers and URLs must never be rewritten: a story id or an image path that
# happens to contain a name is a key, not prose.
_OPAQUE = {
    "id",
    "empireId",
    "empire_id",
    "imageUrl",
    "image_url",
    "coverImageUrl",
    "cover_image_url",
}


def _replace(text: str, old: str, new: str) -> tuple[str, int]:
    # Right edge is anchored so "Kannan" does not match inside "Kannanur";
    # left edge uses an explicit not-a-letter lookbehind instead of \b.
    pattern = re.compile(rf"(?<![A-Za-z]){re.escape(old)}\b")
    return pattern.subn(new, text)


def _rename_all(node, mapping: dict[str, str], counts: dict[str, int]):
    """Rewrite every string in the document, whatever nests it.

    Names appear well beyond page text: image prompts and descriptions drive
    later art regeneration, and QA feedback quotes characters by name. Missing
    those leaves the record pointing at people who no longer exist in the story.
    """
    if isinstance(node, str):
        out = node
        for old, new in mapping.items():
            out, n = _replace(out, old, new)
            counts[old] = counts.get(old, 0) + n
        return out
    if isinstance(node, dict):
        return {
            key: value if key in _OPAQUE else _rename_all(value, mapping, counts)
            for key, value in node.items()
        }
    if isinstance(node, list):
        return [_rename_all(value, mapping, counts) for value in node]
    return node


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", required=True)
    parser.add_argument("--map", required=True, help="JSON: title -> {old: new}")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    renames: dict[str, dict[str, str]] = json.loads(Path(args.map).read_text())
    directory = Path(args.dir)
    by_title = {}
    for path in sorted(directory.glob("*.json")):
        by_title[json.loads(path.read_text())["title"]] = path

    missing = sorted(set(renames) - set(by_title))
    if missing:
        raise SystemExit(f"titles not found in {directory}: {missing}")

    grand = 0
    for title, mapping in renames.items():
        path = by_title[title]
        data = json.loads(path.read_text())
        counts: dict[str, int] = {}

        data = _rename_all(data, mapping, counts)
        zero = [old for old, n in counts.items() if n == 0]
        if zero:
            raise SystemExit(f"{title}: these names were never found: {zero}")
        total = sum(counts.values())
        grand += total
        print(f"  {title[:38]:40} {total:>4} replacements  {counts}")
        if not args.dry_run:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=1))

    verb = "would replace" if args.dry_run else "replaced"
    print(f"\n{verb} {grand} occurrence(s) across {len(renames)} story(ies)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
