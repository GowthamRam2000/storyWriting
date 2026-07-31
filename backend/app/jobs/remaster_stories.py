"""Cloud Run Job entrypoint for remastering already-published stories.

This is a surgical line-edit pass, not a rewrite. It hunts two classes of
mechanical defect in live stories and micro-edits only the offending pages:

1. Banned AI phrases (``nodes._banned_phrase_hits`` — the same list the save
   path guards against for freshly generated stories).
2. Overused repeated "anchor phrase" tics (GLM's tendency to reuse a
   distinctive phrase, e.g. "stone ledge near the temple steps", three or
   more times across a story) via ``story_quality.find_repeated_phrases`` and
   the repeated-phrase entries of ``story_quality.find_ai_prose_issues``.

Every edit is made with the line-edit model (GLM via the existing
``nodes._generate_text_model`` plumbing) — never Gemini — and verified
deterministically before it is accepted: the targeted phrases must be
gone/reduced and the page's word count must stay within +/-20% of the
original. Anything that fails verification, or any LLM error, keeps the
original page and is recorded as ``kept_original``.

Report-first and idempotent: ``JOB_APPLY=0`` (default) never writes to
Firestore. ``JOB_APPLY=1`` persists edited pages, recomputed word counts, and
a bumped ``updated_at`` for stories that actually changed.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import structlog

from app.config import Settings, get_settings
from app.models.page import Page
from app.models.story import Story
from app.pipeline.nodes import _banned_phrase_hits, _generate_text_model
from app.pipeline.prompts import (
    BANNED_PHRASE_MICRO_EDIT_SYSTEM,
    BANNED_PHRASE_MICRO_EDIT_USER,
    REMASTER_PHRASE_VARIATION_SYSTEM,
    REMASTER_PHRASE_VARIATION_USER,
)
from app.pipeline.story_quality import find_ai_prose_issues, find_repeated_phrases
from app.services.firestore import LIVE_STORY_STATUSES, FirestoreService

logger = structlog.get_logger()

_DEFAULT_EMPIRE_IDS = ("chera-dynasty", "chola-empire", "pandya-dynasty")
_STORY_LIST_LIMIT_PER_EMPIRE = 100
_ANCHOR_PHRASE_RE = re.compile(r"Repeated anchor phrase appears \d+ times: '([^']+)'")
_LENGTH_TOLERANCE = 0.2


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return int(raw)


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name, "").strip().lower()
    if not raw:
        return default
    return raw in {"1", "true", "yes", "y", "on"}


def _env_str(name: str, default: str) -> str:
    raw = os.getenv(name, "").strip()
    return raw or default


def _env_list(name: str, default: tuple[str, ...]) -> list[str]:
    raw = os.getenv(name, "").strip()
    if not raw:
        return list(default)
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass
class PageEditOutcome:
    page_number: int
    defect_classes: list[str]
    phrases_targeted: list[str]
    outcome: str  # "edited" | "kept_original" | "skipped_max_edits"
    reason: str | None = None
    new_content: str | None = None

    def to_report(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "page_number": self.page_number,
            "defect_classes": self.defect_classes,
            "phrases_targeted": self.phrases_targeted,
            "outcome": self.outcome,
        }
        if self.reason:
            data["reason"] = self.reason
        return data


def _story_level_defects(full_text: str) -> tuple[list[str], list[str]]:
    """Return (banned_phrases, repeated_phrases) present anywhere in the story."""
    banned = _banned_phrase_hits(full_text)

    repeated: dict[str, None] = dict.fromkeys(
        find_repeated_phrases(full_text, min_count=3)
    )
    for issue in find_ai_prose_issues(full_text, repeated_phrase_min=3)["hard"]:
        match = _ANCHOR_PHRASE_RE.search(issue)
        if match:
            repeated.setdefault(match.group(1), None)

    return banned, list(repeated)


def _phrases_in_page(phrases: list[str], page_content: str) -> list[str]:
    lower = page_content.lower()
    return [phrase for phrase in phrases if phrase.lower() in lower]


def _defect_classes(page_banned: list[str], page_repeated: list[str]) -> list[str]:
    classes: list[str] = []
    if page_banned:
        classes.append("banned_phrase")
    if page_repeated:
        classes.append("repeated_phrase")
    return classes


async def _micro_edit_page(
    settings: Settings,
    system_prompt: str,
    user_prompt: str,
    page_content: str,
) -> str | None:
    """One line-edit call via the GLM plumbing; defensive like
    ``nodes._final_banned_phrase_guard`` — any failure keeps the caller's
    content unchanged by returning None."""
    try:
        raw = await _generate_text_model(
            settings=settings,
            model=settings.line_edit_model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.4,
            max_tokens=len(page_content.split()) * 3 + 500,
            think=False,
            response_mime_type="text/plain",
        )
    except Exception as e:
        logger.warning("remaster.micro_edit_failed", error=str(e)[:300])
        return None
    text = str(raw or "").strip()
    return text or None


async def _remaster_page(
    *,
    settings: Settings,
    page: Page,
    page_banned: list[str],
    page_repeated: list[str],
) -> PageEditOutcome:
    defect_classes = _defect_classes(page_banned, page_repeated)
    phrases_targeted = page_banned + page_repeated
    original_content = page.content
    original_word_count = len(original_content.split())
    content = original_content
    llm_failed = False

    if page_banned:
        edited = await _micro_edit_page(
            settings,
            BANNED_PHRASE_MICRO_EDIT_SYSTEM,
            BANNED_PHRASE_MICRO_EDIT_USER.format(
                phrases=", ".join(page_banned),
                page_content=content,
            ),
            content,
        )
        if edited is None:
            llm_failed = True
        else:
            content = edited

    if page_repeated:
        edited = await _micro_edit_page(
            settings,
            REMASTER_PHRASE_VARIATION_SYSTEM,
            REMASTER_PHRASE_VARIATION_USER.format(
                phrases=", ".join(page_repeated),
                page_content=content,
            ),
            content,
        )
        if edited is None:
            llm_failed = True
        else:
            content = edited

    if content == original_content:
        return PageEditOutcome(
            page_number=page.number,
            defect_classes=defect_classes,
            phrases_targeted=phrases_targeted,
            outcome="kept_original",
            reason="llm_error" if llm_failed else "no_change",
        )

    lower_original = original_content.lower()
    lower_edited = content.lower()
    regressed = [
        phrase
        for phrase in phrases_targeted
        if lower_edited.count(phrase.lower()) >= lower_original.count(phrase.lower())
    ]
    if regressed:
        return PageEditOutcome(
            page_number=page.number,
            defect_classes=defect_classes,
            phrases_targeted=phrases_targeted,
            outcome="kept_original",
            reason=f"phrase_not_reduced: {', '.join(regressed)}",
        )

    new_word_count = len(content.split())
    if original_word_count > 0:
        ratio = new_word_count / original_word_count
        if ratio < (1 - _LENGTH_TOLERANCE) or ratio > (1 + _LENGTH_TOLERANCE):
            return PageEditOutcome(
                page_number=page.number,
                defect_classes=defect_classes,
                phrases_targeted=phrases_targeted,
                outcome="kept_original",
                reason=f"word_count_out_of_bounds: {original_word_count}->{new_word_count}",
            )

    return PageEditOutcome(
        page_number=page.number,
        defect_classes=defect_classes,
        phrases_targeted=phrases_targeted,
        outcome="edited",
        new_content=content,
    )


async def _process_story(
    *,
    firestore: FirestoreService,
    settings: Settings,
    story: Story,
    apply: bool,
    max_edits_per_story: int,
) -> dict[str, Any]:
    full_text = "\n\n".join(page.content for page in story.pages)
    banned_phrases, repeated_phrases = _story_level_defects(full_text)

    page_outcomes: list[PageEditOutcome] = []
    if banned_phrases or repeated_phrases:
        edits_attempted = 0
        for page in sorted(story.pages, key=lambda p: p.number):
            page_banned = _phrases_in_page(banned_phrases, page.content)
            page_repeated = _phrases_in_page(repeated_phrases, page.content)
            if not page_banned and not page_repeated:
                continue

            if edits_attempted >= max_edits_per_story:
                page_outcomes.append(
                    PageEditOutcome(
                        page_number=page.number,
                        defect_classes=_defect_classes(page_banned, page_repeated),
                        phrases_targeted=page_banned + page_repeated,
                        outcome="skipped_max_edits",
                        reason="max_edits_per_story_reached",
                    )
                )
                continue

            edits_attempted += 1
            page_outcomes.append(
                await _remaster_page(
                    settings=settings,
                    page=page,
                    page_banned=page_banned,
                    page_repeated=page_repeated,
                )
            )

    if apply:
        edited_by_number = {
            outcome.page_number: outcome.new_content
            for outcome in page_outcomes
            if outcome.outcome == "edited"
        }
        if edited_by_number:
            new_pages_payload = []
            for page in story.pages:
                new_content = edited_by_number.get(page.number)
                if new_content is not None:
                    updated_page = page.model_copy(
                        update={
                            "content": new_content,
                            "word_count": len(new_content.split()),
                        }
                    )
                else:
                    updated_page = page
                new_pages_payload.append(updated_page.to_firestore())
            await firestore.update_story(
                story.id,
                {"pages": new_pages_payload, "updated_at": datetime.now(UTC)},
            )

    story_report: dict[str, Any] = {
        "story_id": story.id,
        "title": story.title,
        "empire_id": story.empire_id,
        "pages_edited": [outcome.to_report() for outcome in page_outcomes],
    }
    if not page_outcomes:
        story_report["skipped_reason"] = "no_defects_found"

    logger.info(
        "remaster.story_done",
        story_id=story.id,
        title=story.title,
        empire_id=story.empire_id,
        pages_edited=sum(1 for o in page_outcomes if o.outcome == "edited"),
        pages_kept_original=sum(
            1 for o in page_outcomes if o.outcome == "kept_original"
        ),
        pages_skipped=sum(1 for o in page_outcomes if o.outcome == "skipped_max_edits"),
        applied=apply,
    )

    return story_report


def _build_totals(
    story_reports: list[dict[str, Any]], *, apply: bool
) -> dict[str, Any]:
    all_pages = [page for story in story_reports for page in story["pages_edited"]]
    return {
        "stories_scanned": len(story_reports),
        "stories_with_defects": sum(1 for s in story_reports if s["pages_edited"]),
        "pages_targeted": len(all_pages),
        "pages_edited": sum(1 for p in all_pages if p["outcome"] == "edited"),
        "pages_kept_original": sum(
            1 for p in all_pages if p["outcome"] == "kept_original"
        ),
        "pages_skipped_max_edits": sum(
            1 for p in all_pages if p["outcome"] == "skipped_max_edits"
        ),
        "applied": apply,
    }


async def main() -> int:
    settings: Settings = get_settings()

    apply = _env_bool("JOB_APPLY", False)
    story_ids_filter = set(_env_list("JOB_STORY_IDS", ()))
    empire_ids = _env_list("JOB_EMPIRE_IDS", _DEFAULT_EMPIRE_IDS)
    max_edits_per_story = _env_int("JOB_MAX_EDITS_PER_STORY", 6)
    report_path = Path(_env_str("JOB_REPORT_PATH", "remaster_report.json"))

    firestore = FirestoreService(settings)

    logger.info(
        "remaster.start",
        empire_ids=empire_ids,
        apply=apply,
        story_ids_filter=sorted(story_ids_filter) if story_ids_filter else None,
        max_edits_per_story=max_edits_per_story,
    )

    story_reports: list[dict[str, Any]] = []
    for empire_id in empire_ids:
        stories, _ = await firestore.list_stories_by_empire(
            empire_id, limit=_STORY_LIST_LIMIT_PER_EMPIRE
        )
        for story in stories:
            if story.generation_status not in LIVE_STORY_STATUSES:
                continue
            if story_ids_filter and story.id not in story_ids_filter:
                continue
            story_reports.append(
                await _process_story(
                    firestore=firestore,
                    settings=settings,
                    story=story,
                    apply=apply,
                    max_edits_per_story=max_edits_per_story,
                )
            )

    totals = _build_totals(story_reports, apply=apply)
    report = {
        "generated_at": datetime.now(UTC).isoformat(),
        "apply": apply,
        "empire_ids": empire_ids,
        "story_ids_filter": sorted(story_ids_filter) if story_ids_filter else None,
        "max_edits_per_story": max_edits_per_story,
        "stories": story_reports,
        "totals": totals,
    }

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    logger.info(
        "remaster.done",
        stories_scanned=totals["stories_scanned"],
        stories_with_defects=totals["stories_with_defects"],
        pages_edited=totals["pages_edited"],
        pages_kept_original=totals["pages_kept_original"],
        applied=apply,
        report_path=str(report_path),
    )
    return 0


if __name__ == "__main__":
    asyncio.run(main())
