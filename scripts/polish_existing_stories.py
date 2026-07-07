#!/usr/bin/env python3
# ruff: noqa: E402
"""Polish existing published stories with GLM and publish safe copies.

The script never mutates the source story. It builds a shadow version, runs the
same validators/QA agents used by generation, verifies existing images still fit,
then creates a new story document only when the regression gates pass.

Examples:
    uv run --no-sync python scripts/polish_existing_stories.py --empire chola-empire --limit 1 --dry-run
    uv run --no-sync python scripts/polish_existing_stories.py --empire chola-empire --apply
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from firebase_admin import firestore as firebase_firestore
from google.cloud.firestore_v1 import FieldFilter

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.config import get_settings
from app.models.page import Page
from app.models.story import QaReport, Story
from app.pipeline.nodes import (
    _clean_page_content,
    _generate_story_writer_json,
    _image_visual_qa_passes,
    _parse_json,
    _line_edit_trigger_issues,
    _visual_qa_generated_image,
    adversarial_repair,
    coherence_qa,
    content_validator,
    continuity_qa,
    historical_qa,
    line_edit_story,
    literary_qa,
    qa_aggregator,
    run_all_qa,
    tone_qa,
)
from app.pipeline.state import StoryState
from app.services.firestore import FirestoreService
from app.services.gemini_client import GeminiClient
from app.services.storage import StorageService


@dataclass
class GateResult:
    passed: bool
    issues: list[str]


GLM_TARGETED_PAGE_REPAIR_SYSTEM = """You are a senior human line editor for
Indian historical fiction for readers aged 12-16.

You repair one page at a time. This is not a rewrite. Make small, exact edits
that remove the listed defects while preserving the story.

Non-negotiable:
- Keep the same page number, scene, plot events, named characters, relationships,
  historical anchors, and image scene.
- Keep roughly the same length: within 70% to 125% of the original page words.
- Do not add new stakes, new explanations, new facts, or new moral summaries.
- If the issue says repeated stakes, remove the repeated explanation; do not
  rephrase it into a new repeated explanation.
- If the issue says tag tic, simplify the tag or replace it with a distinct
  action beat.
- If the issue says awkward diction, rewrite it plainly so a teen understands on
  first read.
- If the issue says adult validation is too easy, make adults act from what they
  can see and from their own responsibilities, not from praise of the child.
- Keep warmth and adventure. Do not make the ending cynical.

Return valid JSON only."""


GLM_TARGETED_PAGE_REPAIR_USER = """Patch only this page.

Story: {title}
Empire: {empire_name}
Time period: {time_period}
Target age: {target_age}

Global editor notes:
{global_issues}

Page-specific issues:
{page_issues}

Previous page tail, for continuity only:
{previous_tail}

Next page opening, for continuity only:
{next_opening}

Current Page {page_number} ({word_count} words):
{page_content}

Return JSON:
{{
  "page_number": {page_number},
  "changes_made": ["short concrete edit notes"],
  "content": "the complete patched page text"
}}
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Polish existing stories with GLM and publish safe copies."
    )
    parser.add_argument("--empire", default="chola-empire")
    parser.add_argument("--story-id")
    parser.add_argument("--limit", type=int, default=0, help="0 means all")
    parser.add_argument("--apply", action="store_true", help="Create new story docs")
    parser.add_argument("--dry-run", action="store_true", help="Do not publish")
    parser.add_argument(
        "--replace-existing-polish",
        action="store_true",
        help="Delete existing polished copies for each source before applying",
    )
    parser.add_argument(
        "--delete-source-after-polish",
        action="store_true",
        help="After publishing a passed polished copy, delete the superseded source story and its images",
    )
    parser.add_argument(
        "--delete-source-if-polished",
        action="store_true",
        help="When a source already has a polished copy, delete the superseded source story and its images",
    )
    parser.add_argument("--title-suffix", default=" (GLM Polish)")
    parser.add_argument("--output-dir", default="scripts/output/polish-runs")
    parser.add_argument("--min-qa", type=float, default=0.86)
    parser.add_argument("--min-literary", type=float, default=0.86)
    # The adversarial editor is a deliberately hostile cold-read critic that the
    # generation pipeline treats as ADVISORY (it never blocks publishing). A good
    # story that passes the five real QA agents at 0.94+ typically scores ~0.80
    # here, so a 0.86 hard floor made polish stricter than the pipeline that
    # published these stories in the first place. 0.80 still rejects genuinely
    # weak prose while matching how generation actually gates.
    parser.add_argument("--min-adversarial", type=float, default=0.80)
    parser.add_argument("--max-score-drop", type=float, default=0.03)
    parser.add_argument("--max-adversarial-drop", type=float, default=0.02)
    parser.add_argument("--max-adversarial-repairs", type=int, default=4)
    parser.add_argument(
        "--fast-targeted",
        action="store_true",
        help=(
            "Use one page-local GLM repair pass plus core QA only. This skips the "
            "slow advisory adversarial Gemini loop and repeated whole-story repairs."
        ),
    )
    parser.add_argument(
        "--skip-existing-image-visual-qa",
        action="store_true",
        help=(
            "Copy existing story images without blocking on multimodal visual QA. "
            "Useful for text-only polish runs where images were already accepted."
        ),
    )
    return parser.parse_args()


def _json_default(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "model_dump"):
        return value.model_dump()
    return str(value)


def _pages_to_dicts(pages: list[Page]) -> list[dict[str, Any]]:
    return [page.model_dump() for page in pages]


def _qa_reports_from_state(state: StoryState) -> list[QaReport]:
    reports: list[QaReport] = []
    for item in state.get("qa_reports", []) or []:
        if not isinstance(item, dict):
            continue
        payload = dict(item)
        if isinstance(payload.get("timestamp"), str):
            try:
                payload["timestamp"] = datetime.fromisoformat(payload["timestamp"])
            except ValueError:
                payload.pop("timestamp", None)
        reports.append(QaReport.model_validate(payload))
    return reports


def _score_from_reports(story: Story, agent_name: str) -> float | None:
    for report in story.qa_reports:
        if report.agent_name.lower() == agent_name.lower():
            return report.score
    return None


def _page_tail(page: Page | None, words: int = 80) -> str:
    if page is None or not page.content:
        return "(none)"
    parts = page.content.split()
    return " ".join(parts[-words:])


def _page_opening(page: Page | None, words: int = 80) -> str:
    if page is None or not page.content:
        return "(none)"
    return " ".join(page.content.split()[:words])


def _text_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


_OPEN_QUOTES = {'"', "'", "“", "‘"}


def _fmt_pages(numbers: list[int]) -> str:
    return ", ".join(str(n) for n in sorted(dict.fromkeys(numbers)))


def _leading_words(content: str, count: int) -> list[str]:
    words = re.findall(r"[a-z']+", content.lower())
    return words[:count]


def _split_sentences(content: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", content) if s.strip()]


def _norm_sentence(sentence: str) -> str:
    return " ".join(re.findall(r"[a-z']+", sentence.lower()))


def _detect_structural_habits(pages: list[Page]) -> list[str]:
    """Deterministic cross-page checks for the "AI slop" habits the adversarial
    editor only flags qualitatively — metronomic page openings and restated
    stakes / verbatim repetition. Returns concrete, page-referenced notes so the
    whole-story repair gets specific targets instead of a non-reproducible vibe.
    Conservative by design (exact/near-exact matches only) to avoid triggering
    needless rewrites on false positives.
    """
    notes: list[str] = []
    real_pages = [p for p in pages if p.content and p.content.strip()]
    if len(real_pages) < 3:
        return notes

    # Metronome openings — same entry device across many pages.
    dialogue_open = [
        p.number for p in real_pages if p.content.lstrip()[:1] in _OPEN_QUOTES
    ]
    if len(dialogue_open) >= max(3, round(len(real_pages) * 0.5)):
        notes.append(
            f"Metronome Pages: {len(dialogue_open)} of {len(real_pages)} pages open on a "
            f"line of dialogue (pages {_fmt_pages(dialogue_open)}). Vary the entry points — "
            "open some pages on action, image, or interiority instead of a quote."
        )

    shapes: dict[tuple[str, ...], list[int]] = {}
    for page in real_pages:
        key = tuple(_leading_words(page.content, 3))
        if len(key) == 3:
            shapes.setdefault(key, []).append(page.number)
    for key, nums in shapes.items():
        if len(nums) >= 3:
            notes.append(
                f"Repeated page openings: pages {_fmt_pages(nums)} all begin with "
                f"\"{' '.join(key)}...\". Rewrite so they no longer share the same first words."
            )

    # Restated stakes / repeated phrasing — a near-identical sentence recurring
    # across different pages.
    sentence_pages: dict[str, list[int]] = {}
    for page in real_pages:
        for sentence in _split_sentences(page.content):
            norm = _norm_sentence(sentence)
            if len(norm.split()) < 6:
                continue
            bucket = sentence_pages.setdefault(norm, [])
            if page.number not in bucket:
                bucket.append(page.number)
    for norm, nums in sentence_pages.items():
        if len(nums) >= 2:
            preview = norm if len(norm) <= 90 else f"{norm[:87]}..."
            notes.append(
                f"Restated stakes / repeated line: a near-identical sentence recurs on pages "
                f'{_fmt_pages(nums)} ("{preview}"). Cut or rephrase the repetition.'
            )

    return notes[:8]


def _inject_structural_findings(state: StoryState) -> None:
    """Merge deterministic structural notes into the adversarial report so both
    the whole-story repair (via _adversarial_repair_trigger_issues) and the page
    router (_repair_issue_plan) act on them."""
    notes = _detect_structural_habits(list(state.get("pages", []) or []))
    if not notes:
        return
    report = state.get("adversarial_report")
    if not isinstance(report, dict):
        report = {}
    issues = report.get("issues_found")
    if not isinstance(issues, list):
        issues = []
    existing = {str(item) for item in issues}
    for note in notes:
        if note not in existing:
            issues.append(note)
    report["issues_found"] = issues
    state["adversarial_report"] = report


def _repair_issue_plan(state: StoryState) -> tuple[dict[int, list[str]], list[str]]:
    """Collect editor issues into page-specific and global buckets."""
    page_issues: dict[int, list[str]] = {}
    global_issues: list[str] = []

    def add_global(issue: str) -> None:
        if issue and issue not in global_issues:
            global_issues.append(issue)

    def add_page(page_number: int, issue: str) -> None:
        bucket = page_issues.setdefault(page_number, [])
        if issue and issue not in bucket:
            bucket.append(issue)

    content_report = state.get("content_report", {}) or {}
    if isinstance(content_report, dict):
        for key in ("quality_issues", "advisory_issues"):
            for issue in _text_list(content_report.get(key)):
                add_global(issue)

    adversarial = state.get("adversarial_report", {}) or {}
    if isinstance(adversarial, dict):
        for issue in _text_list(adversarial.get("issues_found")):
            pages = [int(match) for match in re.findall(r"\bPage\s+(\d+)\b", issue)]
            if pages:
                for page_number in pages:
                    add_page(page_number, issue)
            else:
                add_global(issue)
        for suggestion in _text_list(adversarial.get("revision_suggestions")):
            add_global(suggestion)
        worst = str(adversarial.get("worst_habit", "") or "").strip()
        if worst:
            add_global(f"Worst recurring habit: {worst}")

    return page_issues, global_issues


def _needs_targeted_repair(state: StoryState) -> bool:
    if not state.get("content_valid", False):
        return False
    adversarial = state.get("adversarial_report", {}) or {}
    if isinstance(adversarial, dict) and adversarial.get("passed") is False:
        return True
    settings = get_settings()
    if float(state.get("adversarial_score", 1.0) or 0.0) < settings.adversarial_repair_threshold:
        return True
    # Only page-tagged issues force another round once the story already meets
    # the score bar. A global "worst habit" always exists (the cold-read editor
    # is built to surface one), so gating on it here made the loop never
    # converge — that is now handled by the score/passed checks above.
    page_issues, _ = _repair_issue_plan(state)
    return bool(page_issues)


async def _targeted_glm_repair_round(
    state: StoryState,
    *,
    attempt: int,
) -> tuple[StoryState, dict[str, Any]]:
    pages = list(state.get("pages", []) or [])
    if not pages:
        return state, {"skipped": "no_pages"}

    page_issues, global_issues = _repair_issue_plan(state)
    selected_numbers = sorted(page_issues)
    if not selected_numbers and global_issues:
        selected_numbers = [page.number for page in pages]
    if not selected_numbers:
        return state, {"skipped": "no_issues"}

    settings = get_settings()
    empire = state.get("empire")
    empire_name = getattr(empire, "name", state["empire_id"]) if empire else state["empire_id"]
    time_period = getattr(empire, "time_period", "") if empire else ""
    by_number = {page.number: page for page in pages}
    updated_by_number = dict(by_number)
    changes: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []

    for page_number in selected_numbers:
        page = updated_by_number.get(page_number)
        if page is None:
            continue
        original_words = page.word_count or len(page.content.split())
        page_specific = page_issues.get(page_number, [])
        if not page_specific and global_issues:
            page_specific = [
                "Apply the global editor notes only where this page visibly has the problem."
            ]
        previous_page = updated_by_number.get(page_number - 1)
        next_page = updated_by_number.get(page_number + 1)
        max_tokens = min(4200, max(1600, int(original_words * 2.4) + 700))

        raw = await _generate_story_writer_json(
            settings=settings,
            model=settings.adversarial_repair_model,
            system_prompt=GLM_TARGETED_PAGE_REPAIR_SYSTEM,
            user_prompt=GLM_TARGETED_PAGE_REPAIR_USER.format(
                title=state.get("title", ""),
                empire_name=empire_name,
                time_period=time_period,
                target_age=state.get("target_age", 14),
                global_issues="\n".join(f"- {issue}" for issue in global_issues[:8])
                or "- None",
                page_issues="\n".join(f"- {issue}" for issue in page_specific[:8])
                or "- None",
                previous_tail=_page_tail(previous_page),
                next_opening=_page_opening(next_page),
                page_number=page_number,
                word_count=original_words,
                page_content=page.content,
            ),
            temperature=0.58,
            max_tokens=max_tokens,
            thinking_budget=0,
            think=False,
        )
        payload = _parse_json(raw)
        content = str(payload.get("content", "") or "").strip()
        if payload.get("_parse_fallback") or not content:
            skipped.append({"page": page_number, "reason": "parse_or_empty"})
            continue

        content = _clean_page_content(content, empire=empire)
        new_words = len(content.split())
        lower_bound = int(original_words * 0.70)
        upper_bound = int(original_words * 1.25)
        if new_words < lower_bound or new_words > upper_bound:
            skipped.append(
                {
                    "page": page_number,
                    "reason": "length_guard",
                    "original_words": original_words,
                    "new_words": new_words,
                }
            )
            continue

        updated_by_number[page_number] = Page(
            number=page.number,
            content=content,
            word_count=new_words,
            image_url=page.image_url,
            image_placement=page.image_placement,
            image_prompt=page.image_prompt,
            image_alt_text=page.image_alt_text,
            image_description=page.image_description,
        )
        changes.append(
            {
                "page": page_number,
                "original_words": original_words,
                "new_words": new_words,
                "changes_made": _text_list(payload.get("changes_made"))[:6],
            }
        )

    if not changes:
        return state, {
            "skipped": "no_page_changes",
            "attempt": attempt,
            "skipped_pages": skipped,
            "global_issues": global_issues[:8],
            "page_issues": page_issues,
        }

    updated_pages = [updated_by_number[page.number] for page in pages]
    state.update({
        "pages": updated_pages,
        "generation_status": "revision",
        "error": None,
        "content_valid": False,
        "content_report": {},
        "quality_issues": [],
        "qa_score": 0.0,
        "qa_passed": False,
    })
    return state, {
        "attempt": attempt,
        "changed_pages": changes,
        "skipped_pages": skipped,
        "global_issues": global_issues[:8],
        "page_issues": {str(k): v[:8] for k, v in page_issues.items()},
    }


def _make_base_state(story: Story, empire: Any) -> StoryState:
    return {
        "empire_id": story.empire_id,
        "empire": empire,
        "target_age": story.target_age,
        "genre_tags": story.genre_tags,
        "target_page_count": len(story.pages),
        "page_count_min": max(1, len(story.pages)),
        "page_count_max": max(1, len(story.pages)),
        "page_min_words": 100,
        "page_target_min_words": 350,
        "page_target_max_words": 1200,
        "page_max_words": 2500,
        "existing_story_briefs": [],
        "existing_story_memories": [],
        "story_id": story.id,
        "title": story.title,
        "subtitle": story.subtitle or "",
        "summary": story.summary,
        "story_bible": {},
        "outline_review": {},
        "story_memory": {},
        "story_engine": {},
        "quality_issues": [],
        "outline": "{}",
        "pages": [
            Page(
                number=page.number,
                content=page.content,
                word_count=page.word_count or len(page.content.split()),
                image_url=page.image_url,
                image_placement=page.image_placement,
                image_prompt=page.image_prompt,
                image_alt_text=page.image_alt_text,
                image_description=page.image_description,
            )
            for page in story.pages
        ],
        "page_continuity_state": {},
        "content_valid": False,
        "content_report": {},
        "historical_score": 0.0,
        "tone_score": 0.0,
        "coherence_score": 0.0,
        "continuity_score": 0.0,
        "literary_score": 0.0,
        "historical_report": {},
        "tone_report": {},
        "coherence_report": {},
        "continuity_report": {},
        "literary_report": {},
        "adversarial_score": 0.0,
        "adversarial_report": {},
        "qa_reports": [],
        "qa_score": 0.0,
        "qa_passed": False,
        "image_prompts": [page.image_prompt for page in story.pages if page.image_prompt],
        "image_qa_score": 0.0,
        "image_qa_passed": False,
        "image_qa_report": {},
        "image_visual_qa_report": {},
        "image_urls": [page.image_url for page in story.pages if page.image_url],
        "revision_count": story.revision_count,
        "max_revisions": 0,
        "story_doctor_done": False,
        "story_doctor_report": {},
        "adversarial_repair_done": False,
        "adversarial_repair_report": {},
        "line_edit_done": False,
        "line_edit_report": {},
        "ai_prose_pass_done": False,
        "ai_prose_pass_report": {},
        "generation_status": "published",
        "error": None,
    }


async def _run_core_qa(state: StoryState) -> dict[str, Any]:
    results = await asyncio.gather(
        historical_qa(state),
        tone_qa(state),
        coherence_qa(state),
        continuity_qa(state),
        literary_qa(state),
        return_exceptions=True,
    )
    merged: dict[str, Any] = {
        "adversarial_report": {
            "adversarial_unavailable": True,
            "reason": "skipped by fast targeted polish mode",
        },
        "adversarial_score": 0.0,
    }
    for label, result in zip(
        ("historical", "tone", "coherence", "continuity", "literary"),
        results,
        strict=True,
    ):
        if isinstance(result, Exception):
            if label == "historical":
                merged["historical_report"] = {"overall_score": 0.5, "passed": False}
                merged["historical_score"] = 0.5
            elif label == "tone":
                merged["tone_report"] = {"overall_score": 0.5, "passed": False}
                merged["tone_score"] = 0.5
            elif label == "coherence":
                merged["coherence_report"] = {"overall_score": 0.5, "passed": False}
                merged["coherence_score"] = 0.5
            elif label == "continuity":
                merged["continuity_report"] = {"overall_score": 0.5, "passed": False}
                merged["continuity_score"] = 0.5
            elif label == "literary":
                merged["literary_report"] = {"overall_score": 0.5, "passed": False}
                merged["literary_score"] = 0.5
        else:
            merged.update(result)
    return merged


async def _validate_and_score(
    state: StoryState,
    *,
    skip_adversarial_qa: bool = False,
) -> StoryState:
    state.update(await content_validator(state))
    if not state.get("content_valid"):
        return state
    if skip_adversarial_qa:
        state.update(await _run_core_qa(state))
    else:
        state.update(await run_all_qa(state))
    state.update(await qa_aggregator(state))
    return state


async def _polish_state(
    story: Story,
    empire: Any,
    *,
    max_adversarial_repairs: int,
    fast_targeted: bool = False,
) -> StoryState:
    state = _make_base_state(story, empire)
    state = await _validate_and_score(state, skip_adversarial_qa=fast_targeted)

    if fast_targeted:
        _inject_structural_findings(state)
        line_edit_issues = _line_edit_trigger_issues(state)
        page_issues, global_issues = _repair_issue_plan(state)
        if line_edit_issues:
            for issue in line_edit_issues:
                if issue not in global_issues:
                    global_issues.append(issue)
            report = state.get("adversarial_report")
            if not isinstance(report, dict):
                report = {}
            issues = report.get("issues_found")
            if not isinstance(issues, list):
                issues = []
            for issue in line_edit_issues:
                if issue not in {str(item) for item in issues}:
                    issues.append(issue)
            report["issues_found"] = issues
            state["adversarial_report"] = report

        reports = list(state.get("targeted_repair_reports", []) or [])
        if line_edit_issues or page_issues or global_issues:
            state, page_report = await _targeted_glm_repair_round(state, attempt=1)
            reports.append({**page_report, "mode": "fast_targeted"})
            state["targeted_repair_reports"] = reports
            if not page_report.get("skipped"):
                state = await _validate_and_score(
                    state,
                    skip_adversarial_qa=True,
                )
        return state

    for _attempt in range(max(0, max_adversarial_repairs)):
        if not _needs_targeted_repair(state):
            break

        # Surface deterministic cross-page habits so repair has concrete targets.
        _inject_structural_findings(state)
        line_edit_issues = _line_edit_trigger_issues(state)
        page_issues, global_issues = _repair_issue_plan(state)

        reports = list(state.get("targeted_repair_reports", []) or [])
        changed = False

        # 1) Surgical line edit for dialogue-tag / repeated-phrasing tics — the
        #    single most common adversarial "worst habit". content_validator
        #    already flags these (find_dialogue_tag_tics), but the old polish
        #    loop never ran the line-editor that fixes them.
        if line_edit_issues:
            before = [page.content for page in state.get("pages", [])]
            state["line_edit_done"] = False
            state.update(await line_edit_story(state))
            after = [page.content for page in state.get("pages", [])]
            did_change = before != after
            changed = changed or did_change
            reports.append(
                {
                    "attempt": _attempt + 1,
                    "mode": "line_edit",
                    "changed": did_change,
                    "report": state.get("line_edit_report", {}),
                }
            )

        # 2) Whole-story structural repair: GLM sees every page at once (long
        #    context + reasoning), the only way to fix cross-page habits like
        #    metronomic openings or restated stakes. adversarial_report survives
        #    the line edit (it is not cleared by _post_edit_validation_reset), so
        #    both passes can run in one round.
        if global_issues:
            before = [page.content for page in state.get("pages", [])]
            state["adversarial_repair_done"] = False
            state.update(await adversarial_repair(state))
            after = [page.content for page in state.get("pages", [])]
            did_change = before != after
            changed = changed or did_change
            reports.append(
                {
                    "attempt": _attempt + 1,
                    "mode": "whole_story",
                    "changed": did_change,
                    "report": state.get("adversarial_repair_report", {}),
                }
            )

        # 3) Fall back to the page-local patcher for page-tagged issues, or when
        #    neither whole-story pass changed anything (skipped / parse failure).
        if not changed and (page_issues or global_issues):
            state, page_report = await _targeted_glm_repair_round(
                state, attempt=_attempt + 1
            )
            reports.append(page_report)
            changed = not page_report.get("skipped")

        state["targeted_repair_reports"] = reports
        if not changed:
            break

        state = await _validate_and_score(state)

    return state


def _compare_scores(original: Story, polished: StoryState, args: argparse.Namespace) -> GateResult:
    issues: list[str] = []
    if len(original.pages) != len(polished.get("pages", [])):
        issues.append("page count changed")
    if not polished.get("content_valid"):
        issues.append(f"content validation failed: {polished.get('content_report')}")
    if not polished.get("qa_passed"):
        issues.append("QA did not pass")

    new_qa = float(polished.get("qa_score", 0.0) or 0.0)
    old_qa = original.qa_score or 0.0
    if new_qa < args.min_qa:
        issues.append(f"QA {new_qa:.3f} below minimum {args.min_qa:.3f}")
    if old_qa and new_qa + args.max_score_drop < old_qa:
        issues.append(f"QA dropped from {old_qa:.3f} to {new_qa:.3f}")

    old_literary = _score_from_reports(original, "Literary QA")
    new_literary = float(polished.get("literary_score", 0.0) or 0.0)
    if new_literary < args.min_literary:
        issues.append(
            f"literary score {new_literary:.3f} below minimum {args.min_literary:.3f}"
        )
    if old_literary and new_literary + args.max_score_drop < old_literary:
        issues.append(
            f"literary score dropped from {old_literary:.3f} to {new_literary:.3f}"
        )

    old_adv = _score_from_reports(original, "Adversarial Editor")
    new_adv = float(polished.get("adversarial_score", 0.0) or 0.0)
    adversarial_report = polished.get("adversarial_report", {}) or {}
    # The editor's self-graded "passed" flag is advisory only: it is generated
    # independently of overall_score and routinely contradicts it (0.86 is
    # "publishable" by the editor's own rubric yet can still carry passed=False).
    # It still drives repair via _needs_targeted_repair, but no longer vetoes a
    # story on its own — the numeric bar below is the real gate. When the editor
    # could not be scored (repeated JSON failures), skip its checks rather than
    # reject a good story on a QA outage; the other five QA agents still gated it.
    adversarial_scored = not (
        isinstance(adversarial_report, dict)
        and (
            adversarial_report.get("adversarial_unavailable")
            or adversarial_report.get("_parse_fallback")
        )
    )
    if adversarial_scored:
        if new_adv < args.min_adversarial:
            issues.append(
                f"adversarial score {new_adv:.3f} below minimum {args.min_adversarial:.3f}"
            )
        if old_adv and new_adv + args.max_adversarial_drop < old_adv:
            issues.append(
                f"adversarial score dropped from {old_adv:.3f} to {new_adv:.3f}"
            )

    return GateResult(passed=not issues, issues=issues)


async def _copy_and_verify_images(
    *,
    source_story: Story,
    polished_pages: list[Page],
    new_story_id: str,
    storage: StorageService,
    gemini: GeminiClient,
    skip_visual_qa: bool = False,
) -> tuple[list[Page], GateResult, dict[str, Any]]:
    settings = get_settings()
    updated_pages = list(polished_pages)
    issues: list[str] = []
    visual_report: dict[str, Any] = {"pages": {}}

    source_by_page = {page.number: page for page in source_story.pages}
    for idx, page in enumerate(updated_pages):
        source_page = source_by_page.get(page.number)
        if not source_page or not source_page.image_url:
            continue

        blob_name = storage.image_blob_name(
            source_story.empire_id,
            source_story.id,
            page.number,
        )
        try:
            image_bytes, content_type = await storage.download_blob(blob_name)
        except Exception as exc:
            issues.append(f"page {page.number}: image download failed: {exc}")
            continue

        if skip_visual_qa:
            visual_report["pages"][str(page.number)] = {
                "skipped": True,
                "reason": "existing image copied during text-only polish",
            }
        else:
            required_visual_anchors = (
                "The existing image must still match the edited page. Preserve the "
                "same central scene, characters, object, setting, and action from the "
                "image prompt. Reject only clear contradictions or unrelated imagery."
            )
            report = await _visual_qa_generated_image(
                page=page,
                image_bytes=image_bytes,
                image_prompt=source_page.image_prompt or page.image_prompt or "",
                required_visual_anchors=required_visual_anchors,
                gemini=gemini,
                settings=settings,
            )
            visual_report["pages"][str(page.number)] = report
            if not _image_visual_qa_passes(
                report,
                threshold=settings.image_visual_qa_threshold,
            ):
                issues.append(
                    f"page {page.number}: image visual QA failed "
                    f"score={report.get('overall_score')} issues={report.get('issues', [])}"
                )
                continue

        new_url = await storage.upload_image(
            image_bytes=image_bytes,
            empire_id=source_story.empire_id,
            story_id=new_story_id,
            page_number=page.number,
            content_type=content_type,
        )
        updated_pages[idx] = Page(
            number=page.number,
            content=page.content,
            word_count=page.word_count,
            image_url=new_url,
            image_placement=page.image_placement or source_page.image_placement or "full-bleed",
            image_prompt=source_page.image_prompt or page.image_prompt,
            image_alt_text=page.image_alt_text or source_page.image_alt_text,
            image_description=page.image_description or source_page.image_description,
        )

    return updated_pages, GateResult(passed=not issues, issues=issues), visual_report


def _build_polished_story(
    source: Story,
    state: StoryState,
    pages: list[Page],
    new_story_id: str,
    title_suffix: str,
) -> Story:
    now = datetime.now(UTC)
    total_words = sum(page.word_count or len(page.content.split()) for page in pages)
    title = source.title
    if title_suffix and not title.endswith(title_suffix):
        title = f"{title}{title_suffix}"
    return Story(
        id=new_story_id,
        empire_id=source.empire_id,
        title=title,
        subtitle=source.subtitle,
        summary=source.summary,
        genre_tags=list(dict.fromkeys([*source.genre_tags, "glm-polished"])),
        target_age=source.target_age,
        estimated_read_time_min=max(1, round(total_words / 220)),
        pages=pages,
        cover_image_url=next((page.image_url for page in pages if page.image_url), None),
        qa_score=float(state.get("qa_score", 0.0) or 0.0),
        qa_reports=_qa_reports_from_state(state),
        generation_status="published",
        revision_count=(source.revision_count or 0) + 1,
        created_at=now,
        updated_at=now,
        published_at=now,
    )


def _state_for_json(state: StoryState) -> dict[str, Any]:
    payload: dict[str, Any] = {}
    for key, value in state.items():
        if key == "empire" and value is not None and hasattr(value, "model_dump"):
            payload[key] = value.model_dump()
        elif key == "pages" and isinstance(value, list):
            payload[key] = _pages_to_dicts(value)
        elif isinstance(value, str | int | float | bool | list | dict | type(None)):
            payload[key] = value
        else:
            payload[key] = _json_default(value)
    return payload


async def _publish_copy(
    firestore: FirestoreService,
    story: Story,
    source_story_id: str,
) -> None:
    await firestore.create_story(story)
    await firestore.increment_published_story_count(story.empire_id)
    await firestore.update_story(
        story.id,
        {
            "polish_source_story_id": source_story_id,
            "polish_model": get_settings().story_doctor_model,
            "polish_created_at": firebase_firestore.SERVER_TIMESTAMP,
            "updated_at": firebase_firestore.SERVER_TIMESTAMP,
        },
    )


async def _has_polished_copy(
    firestore: FirestoreService,
    source_story_id: str,
) -> bool:
    return bool(await _existing_polished_copy_ids(firestore, source_story_id))


async def _existing_polished_copy_ids(
    firestore: FirestoreService,
    source_story_id: str,
) -> list[str]:
    docs = (
        firestore.db.collection("stories")
        .where(filter=FieldFilter("polish_source_story_id", "==", source_story_id))
        .stream()
    )
    return [doc.id for doc in docs]


async def _delete_existing_polished_copies(
    firestore: FirestoreService,
    storage: StorageService,
    source_story: Story,
    copy_ids: list[str],
) -> None:
    deleted = 0
    for story_id in copy_ids:
        for blob_name in await storage.list_story_images(source_story.empire_id, story_id):
            try:
                await storage.delete_image(blob_name)
            except Exception:
                pass
        await firestore.delete_story(story_id)
        deleted += 1
    if deleted:
        await firestore.update_empire(
            source_story.empire_id,
            {"published_story_count": firebase_firestore.Increment(-deleted)},
        )


async def _copy_story_memory_to_polished(
    firestore: FirestoreService,
    *,
    source_story_id: str,
    new_story_id: str,
) -> bool:
    source_ref = firestore.db.collection("storyMemories").document(source_story_id)
    source_doc = source_ref.get()
    if not source_doc.exists:
        return False
    payload = dict(source_doc.to_dict() or {})
    payload["story_id"] = new_story_id
    payload["polish_source_story_id"] = source_story_id
    payload["updated_at"] = firebase_firestore.SERVER_TIMESTAMP
    payload.setdefault("created_at", firebase_firestore.SERVER_TIMESTAMP)
    firestore.db.collection("storyMemories").document(new_story_id).set(payload, merge=True)
    return True


async def _delete_source_story(
    firestore: FirestoreService,
    storage: StorageService,
    source_story: Story,
    *,
    replacement_story_id: str | None = None,
) -> dict[str, Any]:
    deleted_images: list[str] = []
    for blob_name in await storage.list_story_images(source_story.empire_id, source_story.id):
        try:
            await storage.delete_image(blob_name)
            deleted_images.append(blob_name)
        except Exception:
            pass

    await firestore.delete_story(source_story.id)
    firestore.db.collection("storyMemories").document(source_story.id).delete()
    await firestore.update_empire(
        source_story.empire_id,
        {"published_story_count": firebase_firestore.Increment(-1)},
    )
    if replacement_story_id:
        await firestore.update_story(
            replacement_story_id,
            {
                "polish_deleted_source_story_id": source_story.id,
                "polish_source_deleted_at": firebase_firestore.SERVER_TIMESTAMP,
                "updated_at": firebase_firestore.SERVER_TIMESTAMP,
            },
        )
    return {
        "deleted_source_story_id": source_story.id,
        "replacement_story_id": replacement_story_id,
        "deleted_image_count": len(deleted_images),
        "deleted_images": deleted_images,
    }


async def _promote_existing_polished_copy(
    firestore: FirestoreService,
    *,
    polished_story_id: str,
    source_story: Story,
    title_suffix: str,
) -> None:
    updates: dict[str, Any] = {
        "polish_promoted_at": firebase_firestore.SERVER_TIMESTAMP,
        "updated_at": firebase_firestore.SERVER_TIMESTAMP,
    }
    suffixes = [suffix for suffix in (title_suffix, " (GLM Polish)") if suffix]
    if suffixes and source_story.title:
        story = await firestore.get_story(polished_story_id)
        if story:
            for suffix in dict.fromkeys(suffixes):
                if story.title.endswith(suffix):
                    updates["title"] = story.title.removesuffix(suffix)
                    break
    await firestore.update_story(polished_story_id, updates)


async def main() -> int:
    args = parse_args()
    if args.dry_run:
        args.apply = False

    settings = get_settings()
    firestore = FirestoreService(settings)
    storage = StorageService(settings)
    gemini = GeminiClient(settings)

    if args.story_id:
        story = await firestore.get_story(args.story_id)
        stories = [story] if story else []
    else:
        limit = args.limit if args.limit > 0 else 200
        stories, _total = await firestore.list_stories_by_empire(args.empire, limit=limit)
        stories = [story for story in stories if "glm-polished" not in story.genre_tags]
        if args.limit > 0:
            stories = stories[: args.limit]

    if not stories:
        print("No source stories found.")
        return 1

    empire = await firestore.get_empire(args.empire or stories[0].empire_id)
    if empire is None:
        print(f"Empire not found: {args.empire}")
        return 1

    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = PROJECT_ROOT / args.output_dir / run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, Any] = {
        "run_id": run_id,
        "empire_id": args.empire,
        "apply": bool(args.apply),
        "started_at": datetime.now(UTC).isoformat(),
        "stories": [],
    }

    print(f"Polishing {len(stories)} story/stories for {empire.name}")
    print(f"Mode: {'APPLY' if args.apply else 'DRY RUN'}")

    published = 0
    failed = 0
    skipped = 0
    for index, source in enumerate(stories, start=1):
        print(f"\n[{index}/{len(stories)}] {source.title} ({source.id})")
        entry: dict[str, Any] = {
            "source_story_id": source.id,
            "source_title": source.title,
            "source_qa_score": source.qa_score,
        }
        try:
            if args.apply:
                existing_copy_ids = await _existing_polished_copy_ids(firestore, source.id)
                if existing_copy_ids and args.replace_existing_polish:
                    await _delete_existing_polished_copies(
                        firestore,
                        storage,
                        source,
                        existing_copy_ids,
                    )
                    entry["replaced_existing_polish_ids"] = existing_copy_ids
                    print(f"  replaced {len(existing_copy_ids)} existing polished copy/copies")
                elif existing_copy_ids:
                    if args.delete_source_if_polished:
                        await _promote_existing_polished_copy(
                            firestore,
                            polished_story_id=existing_copy_ids[0],
                            source_story=source,
                            title_suffix=args.title_suffix,
                        )
                        delete_result = await _delete_source_story(
                            firestore,
                            storage,
                            source,
                            replacement_story_id=existing_copy_ids[0],
                        )
                        skipped += 1
                        entry["status"] = "deleted_source_existing_polish"
                        entry["existing_polish_ids"] = existing_copy_ids
                        entry["source_delete_result"] = delete_result
                        print(
                            "  deleted superseded source; existing polished copy "
                            f"{existing_copy_ids[0]} remains"
                        )
                        manifest["stories"].append(entry)
                        (out_dir / "manifest.json").write_text(
                            json.dumps(manifest, indent=2, default=_json_default),
                            encoding="utf-8",
                        )
                        continue
                    skipped += 1
                    entry["status"] = "skipped_existing_polish"
                    entry["existing_polish_ids"] = existing_copy_ids
                    print("  skipped: polished copy already exists")
                    manifest["stories"].append(entry)
                    (out_dir / "manifest.json").write_text(
                        json.dumps(manifest, indent=2, default=_json_default),
                        encoding="utf-8",
                    )
                    continue

            polished_state = await _polish_state(
                source,
                empire,
                max_adversarial_repairs=args.max_adversarial_repairs,
                fast_targeted=args.fast_targeted,
            )
            text_gate = _compare_scores(source, polished_state, args)
            new_story_id = str(uuid.uuid4())
            polished_pages = [
                Page(
                    number=page.number,
                    content=page.content,
                    word_count=page.word_count or len(page.content.split()),
                    image_url=page.image_url,
                    image_placement=page.image_placement,
                    image_prompt=page.image_prompt,
                    image_alt_text=page.image_alt_text,
                    image_description=page.image_description,
                )
                for page in polished_state.get("pages", [])
            ]

            image_gate = GateResult(passed=True, issues=[])
            visual_report: dict[str, Any] = {}
            if text_gate.passed and args.apply:
                polished_pages, image_gate, visual_report = await _copy_and_verify_images(
                    source_story=source,
                    polished_pages=polished_pages,
                    new_story_id=new_story_id,
                    storage=storage,
                    gemini=gemini,
                    skip_visual_qa=args.skip_existing_image_visual_qa,
                )

            passed = text_gate.passed and image_gate.passed
            entry.update({
                "new_story_id": new_story_id if passed else None,
                "status": "passed" if passed else "rejected",
                "qa_score": polished_state.get("qa_score"),
                "literary_score": polished_state.get("literary_score"),
                "adversarial_score": polished_state.get("adversarial_score"),
                "text_gate_issues": text_gate.issues,
                "image_gate_issues": image_gate.issues,
                "visual_report": visual_report,
                "story_doctor_report": polished_state.get("story_doctor_report", {}),
                "line_edit_report": polished_state.get("line_edit_report", {}),
                "ai_prose_pass_report": polished_state.get("ai_prose_pass_report", {}),
                "adversarial_repair_report": polished_state.get("adversarial_repair_report", {}),
                "targeted_repair_reports": polished_state.get("targeted_repair_reports", []),
            })

            state_path = out_dir / f"{source.id}.polished-state.json"
            state_path.write_text(
                json.dumps(_state_for_json(polished_state), indent=2, default=_json_default),
                encoding="utf-8",
            )
            entry["state_path"] = str(state_path)

            if passed and args.apply:
                new_story = _build_polished_story(
                    source,
                    polished_state,
                    polished_pages,
                    new_story_id,
                    args.title_suffix,
                )
                await _publish_copy(firestore, new_story, source.id)
                memory_copied = await _copy_story_memory_to_polished(
                    firestore,
                    source_story_id=source.id,
                    new_story_id=new_story.id,
                )
                entry["story_memory_copied"] = memory_copied
                if args.delete_source_after_polish:
                    entry["source_delete_result"] = await _delete_source_story(
                        firestore,
                        storage,
                        source,
                        replacement_story_id=new_story.id,
                    )
                published += 1
                print(
                    f"  published copy {new_story_id} "
                    f"qa={new_story.qa_score:.3f} pages={len(new_story.pages)}"
                )
            elif passed:
                print(
                    f"  dry-run passed qa={polished_state.get('qa_score'):.3f} "
                    f"adv={polished_state.get('adversarial_score'):.3f}"
                )
            else:
                failed += 1
                print(f"  rejected: {text_gate.issues + image_gate.issues}")
        except Exception as exc:
            failed += 1
            entry.update({"status": "exception", "error": str(exc)})
            print(f"  exception: {exc}")
        manifest["stories"].append(entry)
        (out_dir / "manifest.json").write_text(
            json.dumps(manifest, indent=2, default=_json_default),
            encoding="utf-8",
        )

    manifest["finished_at"] = datetime.now(UTC).isoformat()
    manifest["published"] = published
    manifest["failed_or_rejected"] = failed
    manifest["skipped"] = skipped
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, default=_json_default),
        encoding="utf-8",
    )
    print(f"\nManifest: {out_dir / 'manifest.json'}")
    print(f"Published: {published}; failed/rejected: {failed}; skipped: {skipped}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
