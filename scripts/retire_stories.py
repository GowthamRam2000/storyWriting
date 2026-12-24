#!/usr/bin/env python3
"""Retire specific published stories by id.

Retiring is a status write, not a delete: ``generation_status="retired"`` drops a
story out of every reader-facing listing and out of the live story count, and is
reversible with ``--status published``.

Usage:
  backend/.venv/bin/python scripts/retire_stories.py --ids a1b2 c3d4 --dry-run
  backend/.venv/bin/python scripts/retire_stories.py --ids-file retire.txt

Ids may be full document ids or unambiguous prefixes of at least 8 characters.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.firestore import FirestoreService  # noqa: E402

_MIN_PREFIX = 8


def _resolve(db, prefix: str) -> tuple[str, dict]:
    """Map an id or id-prefix to exactly one story document."""
    doc = db.collection("stories").document(prefix).get()
    if doc.exists:
        return doc.id, doc.to_dict() or {}
    if len(prefix) < _MIN_PREFIX:
        raise SystemExit(
            f"{prefix!r}: prefix too short, give at least {_MIN_PREFIX} chars"
        )
    matches = [
        d
        for d in db.collection("stories")
        .select(["title", "generation_status"])
        .stream()
        if d.id.startswith(prefix)
    ]
    if not matches:
        raise SystemExit(f"{prefix!r}: no story found")
    if len(matches) > 1:
        raise SystemExit(f"{prefix!r}: ambiguous, matches {[d.id for d in matches]}")
    full = matches[0].id
    return full, (db.collection("stories").document(full).get().to_dict() or {})


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ids", nargs="*", default=[], help="story ids or prefixes")
    parser.add_argument("--ids-file", help="file with one id or prefix per line")
    parser.add_argument("--status", default="retired", help="status to write")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    ids = list(args.ids)
    if args.ids_file:
        ids += [
            line.split("#")[0].strip()
            for line in Path(args.ids_file).read_text().splitlines()
            if line.split("#")[0].strip()
        ]
    if not ids:
        parser.error("give --ids or --ids-file")

    firestore = FirestoreService()
    db = firestore.db
    targets = [_resolve(db, raw) for raw in ids]

    for full, data in targets:
        current = data.get("generation_status") or data.get("generationStatus") or "?"
        print(f"  {full}  {current:>10} -> {args.status}   {data.get('title', '?')}")

    if args.dry_run:
        print(f"\ndry run — {len(targets)} story(ies) unchanged")
        return 0

    for full, data in targets:
        # Older documents carry the camelCase spelling; write whichever keys the
        # document already has so no stale field is left contradicting the new
        # status.
        payload = {"generation_status": args.status}
        if "generationStatus" in data:
            payload["generationStatus"] = args.status
        await firestore.update_story(full, payload)
        print(f"  updated {full}")

    print(f"\n{len(targets)} story(ies) set to {args.status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
