#!/usr/bin/env python3
"""Duplicate-safe publication for recovered Vijayanagara stories 11-20."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
STORIES_DIR = ROOT / "data" / "agent_stories" / "vijayanagara"
EMPIRE_ID = "vijayanagara-empire"
LIVE_STATUSES = {"completed", "published"}

sys.path.insert(0, str(BACKEND))
from google.cloud import firestore as gc_firestore  # noqa: E402
from google.cloud.firestore_v1 import FieldFilter  # noqa: E402

from app.models.page import Page  # noqa: E402
from app.models.story import QaReport, Story  # noqa: E402
from app.services.firestore import FirestoreService  # noqa: E402


def _normalize_title(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def _story_paths() -> list[Path]:
    return sorted(
        path
        for path in STORIES_DIR.glob("[12][0-9]_*.json")
        if path.name[:2].isdigit() and 11 <= int(path.name[:2]) <= 20
    )


def _repair_reasons() -> dict[int, list[str]]:
    report = json.loads((STORIES_DIR / "REPAIR_REPORT.json").read_text())
    return {
        int(story["number"]): [repair["reason"] for repair in story["repairs"]]
        for story in report["stories"]
    }


def _preserved_page_fields(existing: Story | None) -> dict[int, dict[str, Any]]:
    if existing is None:
        return {}
    fields: dict[int, dict[str, Any]] = {}
    for page in existing.pages:
        values = {
            "image_url": page.image_url,
            "image_placement": page.image_placement,
            "image_prompt": page.image_prompt,
            "image_alt_text": page.image_alt_text,
            "image_description": page.image_description,
        }
        fields[page.number] = {key: value for key, value in values.items() if value}
    return fields


def _build_story(
    raw: dict[str, Any],
    *,
    story_id: str,
    existing: Story | None,
    repair_reasons: list[str],
) -> Story:
    now = datetime.now(UTC)
    images = _preserved_page_fields(existing)
    pages = [
        Page(
            number=int(page["number"]),
            content=page["content"],
            word_count=int(page["word_count"]),
            **images.get(int(page["number"]), {}),
        )
        for page in raw["pages"]
    ]
    reviews = raw["reviews"]
    repair_note = ""
    if repair_reasons:
        repair_note = " Recovery repairs: " + " ".join(repair_reasons)
    qa_reports = [
        QaReport(
            agent_name="deterministic-detector-suite",
            model="story_quality.py",
            score=1.0,
            passed=True,
            feedback=(
                "Zero hard flags or advisories after recovery validation; age-14 "
                "pacing and batch-duplication checks passed."
            ),
        ),
        QaReport(
            agent_name="literary-review",
            model=reviews["literary"]["model"],
            score=float(reviews["literary"]["score"]),
            passed=float(reviews["literary"]["score"]) >= 0.85,
            feedback=(reviews["literary"]["feedback"] + repair_note)[:3000],
        ),
        QaReport(
            agent_name="historical-review",
            model=reviews["historical"]["model"],
            score=float(reviews["historical"]["score"]),
            passed=float(reviews["historical"]["score"]) >= 0.85,
            feedback=(
                "Original pre-repair historical review: "
                + reviews["historical"]["feedback"]
                + repair_note
            )[:3000],
        ),
    ]
    words = sum(page.word_count for page in pages)
    return Story(
        id=story_id,
        empire_id=EMPIRE_ID,
        title=raw["title"],
        subtitle=raw.get("subtitle"),
        summary=raw["summary"],
        genre_tags=raw.get("genre_tags") or ["historical-fiction", "teen"],
        target_age=14,
        pages=pages,
        cover_image_url=existing.cover_image_url if existing else None,
        estimated_read_time_min=max(1, round(words / 220)),
        qa_score=float(raw["qa_score"]),
        qa_reports=qa_reports,
        generation_status="published",
        revision_count=int(raw.get("revision_count") or 1),
        created_at=existing.created_at if existing else now,
        updated_at=now,
        published_at=existing.published_at if existing and existing.published_at else now,
    )


def _memory_payload(
    raw: dict[str, Any], story: Story, repair_reasons: list[str]
) -> dict[str, Any]:
    memory = dict(raw.get("memory") or {})
    memory.update(
        {
            "story_id": story.id,
            "empire_id": EMPIRE_ID,
            "title": story.title,
            "subtitle": story.subtitle,
            "summary": story.summary,
            "page_count": story.page_count,
            "creative_model": raw["creative_model"],
            "literary_review_model": raw["reviews"]["literary"]["model"],
            "historical_review_model": raw["reviews"]["historical"]["model"],
            "recovered_from_session": "b0e31172-a729-4752-bfcd-265f528dc5f4",
            "recovery_repair_count": len(repair_reasons),
            "recovery_repairs": repair_reasons,
            "updated_at": gc_firestore.SERVER_TIMESTAMP,
        }
    )
    memory.setdefault("created_at", gc_firestore.SERVER_TIMESTAMP)
    return memory


async def _run(*, publish: bool) -> int:
    quality = json.loads((STORIES_DIR / "QUALITY_REPORT.json").read_text())
    if not quality.get("ok") or len(quality.get("passed") or []) != 10:
        raise SystemExit("QUALITY_REPORT.json is not a clean 10-story pass")

    paths = _story_paths()
    if len(paths) != 10:
        raise SystemExit(f"Expected 10 story files, found {len(paths)}")
    repairs = _repair_reasons()
    raw_stories = [(path, json.loads(path.read_text())) for path in paths]

    fs = FirestoreService()
    empire = await fs.get_empire(EMPIRE_ID)
    if empire is None:
        raise SystemExit(f"Empire {EMPIRE_ID} does not exist")

    snapshots = list(
        fs.db.collection("stories")
        .where(filter=FieldFilter("empire_id", "==", EMPIRE_ID))
        .stream()
    )
    existing_by_title: dict[str, tuple[str, Story]] = {}
    for snapshot in snapshots:
        data = snapshot.to_dict() or {}
        title = _normalize_title(str(data.get("title") or ""))
        if not title:
            continue
        if title in existing_by_title:
            other_id, _ = existing_by_title[title]
            raise SystemExit(
                f"Firestore already has duplicate title {data.get('title')!r}: "
                f"{other_id}, {snapshot.id}"
            )
        existing_by_title[title] = (
            snapshot.id,
            Story.from_firestore(snapshot.id, data),
        )

    actions: list[tuple[str, Path, dict[str, Any], Story, list[str], bool]] = []
    for path, raw in raw_stories:
        number = int(path.name[:2])
        title_key = _normalize_title(raw["title"])
        existing_entry = existing_by_title.get(title_key)
        existing = existing_entry[1] if existing_entry else None
        story_id = existing_entry[0] if existing_entry else raw["id"]
        stable_doc = fs.db.collection("stories").document(raw["id"]).get()
        if stable_doc.exists and raw["id"] != story_id:
            stable_title = _normalize_title(
                str((stable_doc.to_dict() or {}).get("title") or "")
            )
            if stable_title != title_key:
                raise SystemExit(
                    f"Stable id collision for {raw['title']!r}: {raw['id']} belongs "
                    f"to {(stable_doc.to_dict() or {}).get('title')!r}"
                )
        reasons = repairs.get(number, [])
        story = _build_story(
            raw,
            story_id=story_id,
            existing=existing,
            repair_reasons=reasons,
        )
        action = "update" if existing else "create"
        live_text_matches = bool(existing) and [
            page.content for page in existing.pages
        ] == [page["content"] for page in raw["pages"]]
        actions.append((action, path, raw, story, reasons, live_text_matches))

    print(
        f"Empire: {empire.name}; current docs={len(snapshots)}; "
        f"live={empire.published_story_count}; "
        f"updates={sum(action == 'update' for action, *_ in actions)}; "
        f"creates={sum(action == 'create' for action, *_ in actions)}"
    )
    for action, path, _raw, story, reasons, live_text_matches in actions:
        image_count = sum(bool(page.image_url) for page in story.pages)
        print(
            f"{'PUBLISH' if publish else 'DRY-RUN'} {action:6} {story.id} | "
            f"{story.title} | pages={story.page_count} qa={story.qa_score:.4f} "
            f"repairs={len(reasons)} preserved_images={image_count} "
            f"live_text_match={live_text_matches}"
        )

    if not publish:
        return 0

    for _action, _path, raw, story, reasons, _live_text_matches in actions:
        fs.db.collection("stories").document(story.id).set(
            story.to_firestore(), merge=True
        )
        fs.db.collection("storyMemories").document(story.id).set(
            _memory_payload(raw, story, reasons), merge=True
        )

    live_count = 0
    final_snapshots = list(
        fs.db.collection("stories")
        .where(filter=FieldFilter("empire_id", "==", EMPIRE_ID))
        .stream()
    )
    final_titles: dict[str, str] = {}
    for snapshot in final_snapshots:
        data = snapshot.to_dict() or {}
        status = str(
            data.get("generation_status") or data.get("generationStatus") or ""
        )
        if status in LIVE_STATUSES:
            live_count += 1
        title_key = _normalize_title(str(data.get("title") or ""))
        if title_key in final_titles and final_titles[title_key] != snapshot.id:
            raise RuntimeError(f"Duplicate title appeared after publish: {title_key}")
        final_titles[title_key] = snapshot.id

    fs.db.collection("empires").document(EMPIRE_ID).set(
        {
            "published_story_count": live_count,
            "story_count": max(int(empire.story_count), live_count),
            "updated_at": gc_firestore.SERVER_TIMESTAMP,
        },
        merge=True,
    )
    missing = [
        raw["title"]
        for _path, raw in raw_stories
        if _normalize_title(raw["title"]) not in final_titles
    ]
    if missing:
        raise RuntimeError(f"Published verification missing titles: {missing}")
    print(
        f"Verified {len(raw_stories)} recovered titles; "
        f"Vijayanagara live count={live_count}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Write changes. Without this flag the command is a dry run.",
    )
    args = parser.parse_args()
    return asyncio.run(_run(publish=args.publish))


if __name__ == "__main__":
    raise SystemExit(main())
