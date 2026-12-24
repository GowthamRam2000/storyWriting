#!/usr/bin/env python3
"""Push edited page text of existing stories back to Firestore.

Companion to an export of live stories: edit `pages[].content` locally, then run
this to write only the page array back. Media fields, status, scores and every
other document field are left untouched, so an edited export cannot silently
drop a story's images.

Usage:
  backend/.venv/bin/python scripts/update_story_text.py --dir data/agent_stories/_chola_survivors --dry-run
  backend/.venv/bin/python scripts/update_story_text.py --dir data/agent_stories/_chola_survivors
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.firestore import FirestoreService  # noqa: E402

# Text-bearing page keys we will overwrite. Image *prompts* and *descriptions*
# are prose and must track the story (a renamed character has to be renamed in
# the prompt that will regenerate her picture); image URLs are keys and are
# always carried through from the live document untouched.
_TEXT_KEYS = (
    "content",
    "image_prompt",
    "image_description",
    "image_alt_text",
)

# Top-level prose fields that can name a character. Deliberately excludes
# `qa_reports`: an export taken from the read API camelCases that structure's
# nested keys, so writing it back would silently reshape the schema. It is
# internal review commentary on superseded drafts and is not reader-facing.
_DOC_TEXT_KEYS = ("title", "subtitle", "summary")


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def _camel(snake: str) -> str:
    head, *rest = snake.split("_")
    return head + "".join(part.title() for part in rest)


def _lookup(edited: dict, key: str):
    """Read a field from an export that may use either naming convention.

    Firestore stores snake_case; the read API serves camelCase. An export taken
    from the API therefore never matches the live document's key spelling, and a
    naive same-key lookup silently skips every multi-word field.
    """
    if key in edited:
        return edited[key]
    return edited.get(_camel(key))


def _merge_pages(live: list[dict], edited: list[dict]) -> tuple[list[dict], int]:
    """Overlay edited text onto the live page maps, preserving all other keys."""
    if len(live) != len(edited):
        raise SystemExit(f"page count differs: live={len(live)} edited={len(edited)}")
    merged: list[dict] = []
    changed = 0
    for live_page, edited_page in zip(live, edited, strict=True):
        page = dict(live_page)
        if _lookup(edited_page, "content") is None:
            raise SystemExit("edited page is missing 'content'")
        touched = False
        for key in _TEXT_KEYS:
            if key not in live_page:
                continue
            value = _lookup(edited_page, key)
            if value is None:
                continue
            if value != live_page.get(key):
                touched = True
            page[key] = value
        if touched:
            changed += 1
        count = _word_count(page["content"])
        for key in ("word_count", "wordCount"):
            if key in page:
                page[key] = count
        merged.append(page)
    return merged, changed


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", required=True, help="directory of exported story JSON")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    directory = Path(args.dir)
    files = sorted(directory.glob("*.json"))
    if not files:
        raise SystemExit(f"no story JSON in {directory}")

    firestore = FirestoreService()
    db = firestore.db
    total_changed = 0

    for path in files:
        edited = json.loads(path.read_text())
        story_id = edited.get("id") or path.stem
        doc = db.collection("stories").document(story_id).get()
        if not doc.exists:
            raise SystemExit(f"{story_id}: not in Firestore")
        data = doc.to_dict() or {}
        merged, changed = _merge_pages(
            data.get("pages") or [], edited.get("pages") or []
        )
        total_changed += changed
        images = sum(1 for p in merged if p.get("image_url") or p.get("imageUrl"))

        payload: dict = {"pages": merged}
        doc_changed = []
        for key in _DOC_TEXT_KEYS:
            if key not in data:
                continue
            value = _lookup(edited, key)
            if value is not None and value != data.get(key):
                payload[key] = value
                doc_changed.append(key)

        extra = f" fields={doc_changed}" if doc_changed else ""
        print(
            f"  {data.get('title', '?')[:38]:40} pages_changed={changed:>2} "
            f"images_kept={images}{extra}"
        )
        if (changed or doc_changed) and not args.dry_run:
            await firestore.update_story(story_id, payload)

    verb = "would update" if args.dry_run else "updated"
    print(f"\n{verb} {total_changed} page(s) across {len(files)} story(ies)")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
