#!/usr/bin/env python3
"""Publish gated agent-authored stories to Firestore (text only).

Usage:
  backend/.venv/bin/python scripts/publish_agent_stories.py --empire pallava-empire --dry-run
  backend/.venv/bin/python scripts/publish_agent_stories.py --empire pallava-empire

Uses Settings + FirestoreService (ADC). Calls no model and skips images.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.models.page import Page  # noqa: E402
from app.models.story import QaReport, Story  # noqa: E402
from app.pipeline.story_quality import story_text_sha  # noqa: E402
from app.services.firestore import FirestoreService  # noqa: E402


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def stories_dir(empire_id: str) -> Path:
    base = ROOT / "data" / "agent_stories"
    primary = base / empire_id
    if primary.is_dir():
        return primary
    for suffix in ("-empire", "-kingdom", "-dynasty", "-sultanate"):
        if empire_id.endswith(suffix):
            alt = base / empire_id[: -len(suffix)]
            if alt.is_dir():
                return alt
    return primary


def load_story(path: Path) -> Story:
    raw = json.loads(path.read_text())
    pages: list[Page] = []
    for p in raw.get("pages") or []:
        content = p["content"]
        pages.append(
            Page(
                number=int(p["number"]),
                content=content,
                word_count=int(p.get("word_count") or _word_count(content)),
                image_url=p.get("image_url"),
                image_placement=p.get("image_placement"),
                image_prompt=p.get("image_prompt"),
                image_alt_text=p.get("image_alt_text"),
                image_description=p.get("image_description"),
            )
        )
    if raw.get("qa_score") is None:
        raise SystemExit(f"{path.name}: no qa_score; record the independent reader's score first")
    now = datetime.now(UTC)
    reviews = raw.get("reviews") or {}
    qa_reports = []
    for kind in ("literary", "historical"):
        review = reviews.get(kind)
        if isinstance(review, dict) and review.get("model"):
            qa_reports.append(
                QaReport(
                    agent_name=f"{kind}_review",
                    model=str(review["model"]),
                    score=float(review.get("score") or raw["qa_score"]),
                    passed=True,
                    feedback=str(review.get("notes") or ""),
                )
            )
    if not qa_reports:
        qa_reports = [
            QaReport(
                agent_name="agent_quality_gate",
                model=str(raw.get("prose_model") or "not recorded"),
                score=float(raw["qa_score"]),
                passed=True,
                feedback=raw.get("qa_feedback") or "Mechanical gate passed; no reader's review recorded.",
            )
        ]
    return Story(
        id=raw["id"],
        empire_id=raw["empire_id"],
        title=raw["title"],
        subtitle=raw.get("subtitle"),
        summary=raw.get("summary") or "",
        genre_tags=raw.get("genre_tags")
        or ["historical-fiction", "young-readers"],
        target_age=int(raw.get("target_age") or 12),
        pages=pages,
        cover_image_url=raw.get("cover_image_url"),
        qa_score=float(raw["qa_score"]),
        qa_reports=qa_reports,
        generation_status="published",
        revision_count=int(raw.get("revision_count") or 0),
        created_at=now,
        updated_at=now,
        published_at=now,
    )


def unreviewed_kinds(raw: dict) -> list[str]:
    """Reviews that were given for an earlier text than the one being published."""
    sha = story_text_sha(raw.get("pages") or [])
    reviews = raw.get("reviews") or {}
    return [
        kind
        for kind in ("literary", "historical")
        if (reviews.get(kind) or {}).get("text_sha") not in (None, sha)
    ]


def preserve_existing_media(
    story: Story, existing: Story, art_pages: list[int] | None = None
) -> int:
    """Carry published media and stable timestamps into a text-only repair.

    Paintings stay on their page number, unless the retelling has moved its scenes:
    art_pages then names the page for each published painting, in order.
    """
    existing_pages = {page.number: page for page in existing.pages}
    if art_pages is not None:
        painted = sorted(
            (page for page in existing.pages if page.image_url),
            key=lambda page: page.number,
        )
        if len(painted) != len(art_pages):
            raise SystemExit(
                f"{story.id}: art_pages names {len(art_pages)} pages "
                f"but {len(painted)} are painted"
            )
        existing_pages = dict(zip(art_pages, painted, strict=True))
    preserved_images = 0
    for page in story.pages:
        existing_page = existing_pages.get(page.number)
        if existing_page is None:
            continue
        for field in (
            "image_url",
            "image_placement",
            "image_prompt",
            "image_alt_text",
            "image_description",
        ):
            if getattr(page, field) is None:
                setattr(page, field, getattr(existing_page, field))
        if page.image_url:
            preserved_images += 1

    story.cover_image_url = story.cover_image_url or existing.cover_image_url
    story.created_at = existing.created_at
    story.published_at = existing.published_at or story.published_at
    return preserved_images


async def publish(empire_id: str, paths: list[Path], dry_run: bool) -> None:
    fs = FirestoreService()
    empire = await fs.get_empire(empire_id)
    if empire is None:
        raise SystemExit(f"{empire_id} not found in Firestore")
    print(f"Empire: {empire.name} ({empire.id})")

    for path in paths:
        story = load_story(path)
        if story.empire_id != empire_id:
            raise SystemExit(
                f"{path.name}: empire_id {story.empire_id} != --empire {empire_id}"
            )
        raw = json.loads(path.read_text())
        stale = unreviewed_kinds(raw)
        if stale:
            print(f"  WARNING {path.name}: text changed since its {' and '.join(stale)} review")
        existing = await fs.get_story(story.id)
        preserved_images = (
            preserve_existing_media(story, existing, raw.get("art_pages"))
            if existing is not None
            else 0
        )
        print(
            f"{'[dry-run] ' if dry_run else ''}"
            f"publish {story.id} | {story.title} | pages={story.page_count} "
            f"| exists={existing is not None} | images={preserved_images}"
        )
        if dry_run:
            continue
        if existing is None:
            await fs.create_story(story)
            await fs.increment_published_story_count(empire_id)
        else:
            # Update known story fields without deleting unrelated document metadata.
            await fs.update_story(story.id, story.to_firestore())
        print(f"  saved {story.id}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--empire", default="pallava-empire")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true", help="Skip quality report filter")
    parser.add_argument("--only", nargs="*", help="Specific json filenames")
    args = parser.parse_args()

    directory = stories_dir(args.empire)
    if args.only:
        paths = [directory / name for name in args.only]
    else:
        paths = sorted(
            p
            for p in directory.glob("*.json")
            if p.name not in {"QUALITY_REPORT.json", "IMAGE_PLAN.json"}
            and not p.name.startswith("_")
        )

    report = directory / "QUALITY_REPORT.json"
    if not args.force and report.exists():
        data = json.loads(report.read_text())
        failed_ids = {f["file"] for f in data.get("failed") or []}
        paths = [p for p in paths if p.name not in failed_ids]
        print(f"Using quality report; publishing {len(paths)} passed files")
    elif not args.force:
        print(
            "No QUALITY_REPORT.json — run "
            f"scripts/gate_agent_stories.py --empire {args.empire} first (or pass --force)"
        )
        return 1

    missing = [p for p in paths if not p.exists()]
    if missing:
        print("Missing:", ", ".join(str(m) for m in missing))
        return 1

    asyncio.run(publish(args.empire, paths, dry_run=args.dry_run))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
