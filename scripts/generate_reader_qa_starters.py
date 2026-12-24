#!/usr/bin/env python3
# ruff: noqa: E402
"""Generate per-story "Ask the Owl" starter questions with Gemini Flash.

Each published story gets exactly four short, story-specific questions a curious
10-16 year old might ask the owl. The list is stored on the story document so the
reader UI can offer real prompts instead of generic ones.

Examples:
    uv run --no-sync python scripts/generate_reader_qa_starters.py --empire gupta-empire --dry-run
    uv run --no-sync python scripts/generate_reader_qa_starters.py --empire gupta-empire --apply
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("GOOGLE_CLOUD_AUTH_MODE", "adc")

from app.config import get_settings
from app.models.story import Story
from app.services.firestore import FirestoreService
from app.services.gemini_client import GeminiClient

STARTER_COUNT = 4
MAX_WORDS_PER_STARTER = 12

STARTER_SYSTEM_PROMPT = """You write the opening questions a curious young reader
would type into a story companion called "the owl".

Rules:
- Produce EXACTLY 4 questions.
- Each question is at most 12 words and ends with a question mark.
- Each question must be specific to THIS story: name a character, place, or
  object that actually appears in the excerpts you are given.
- Ask about history, craft, motive, or how things worked - things the owl can
  actually explain to a 10-16 year old.
- No religion, no devotional or theological questions.
- Never spoil the ending: do not reveal or ask about what happens on the final
  page.
- No meta questions about the author, the AI, or the website.

Return valid JSON only."""

STARTER_USER_PROMPT = """Story title: {title}
Summary: {summary}

Opening page:
{first_page}

Final page (context for you only - never spoil it):
{last_page}

Return JSON:
{{"questions": ["question 1", "question 2", "question 3", "question 4"]}}
"""

STARTER_RETRY_SUFFIX = """
Your previous reply could not be parsed. Reply with nothing but the JSON object,
no prose and no code fences: a single key "questions" holding an array of exactly
4 strings, each at most 12 words and ending with "?".
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description='Generate "Ask the Owl" starter questions for published stories.'
    )
    parser.add_argument("--empire", default="chola-empire")
    parser.add_argument("--story-id")
    parser.add_argument("--limit", type=int, default=0, help="0 means all")
    parser.add_argument(
        "--apply", action="store_true", help="Write starters to Firestore"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Do not write (default behaviour)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate even when the story already has starters",
    )
    return parser.parse_args()


def _excerpt(text: str, words: int = 220) -> str:
    parts = (text or "").split()
    if not parts:
        return "(empty)"
    trimmed = " ".join(parts[:words])
    return f"{trimmed}..." if len(parts) > words else trimmed


def _parse_starters(raw: str) -> list[str]:
    """Extract a clean list of starter questions, or [] when unusable."""
    payload = _load_json_object(raw)
    if payload is None:
        return []
    questions = payload.get("questions")
    if not isinstance(questions, list):
        return []

    cleaned: list[str] = []
    seen: set[str] = set()
    for item in questions:
        if not isinstance(item, str):
            return []
        text = re.sub(r"\s+", " ", item).strip().strip("-*").strip()
        if not text or not text.endswith("?"):
            return []
        if len(text.split()) > MAX_WORDS_PER_STARTER:
            return []
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(text)

    return cleaned if len(cleaned) == STARTER_COUNT else []


def _load_json_object(raw: str) -> dict[str, Any] | None:
    text = (raw or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"```\s*$", "", text).strip()
    try:
        payload = json.loads(text)
    except (TypeError, ValueError):
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            return None
        try:
            payload = json.loads(match.group(0))
        except ValueError:
            return None
    return payload if isinstance(payload, dict) else None


def should_skip(story: Story, *, force: bool) -> bool:
    return bool(story.reader_qa_starters) and not force


async def generate_starters(
    gemini: GeminiClient,
    story: Story,
    *,
    model: str,
    temperature: float = 0.4,
) -> list[str]:
    """Ask Gemini for starters; retry once with a stricter instruction."""
    pages = sorted(story.pages, key=lambda page: page.number)
    user_prompt = STARTER_USER_PROMPT.format(
        title=story.title,
        summary=story.summary or "(none)",
        first_page=_excerpt(pages[0].content) if pages else "(none)",
        last_page=_excerpt(pages[-1].content) if pages else "(none)",
    )

    for attempt in (1, 2):
        prompt = user_prompt if attempt == 1 else f"{user_prompt}{STARTER_RETRY_SUFFIX}"
        try:
            raw = await gemini.generate(
                model=model,
                system_prompt=STARTER_SYSTEM_PROMPT,
                user_prompt=prompt,
                temperature=temperature,
                max_tokens=1024,
                response_mime_type="application/json",
            )
        except Exception as exc:
            print(f"  warning: gemini call failed on attempt {attempt}: {exc}")
            return []
        starters = _parse_starters(raw)
        if starters:
            return starters
    return []


async def main() -> int:
    args = parse_args()
    if args.dry_run:
        args.apply = False

    settings = get_settings()
    firestore = FirestoreService(settings)
    gemini = GeminiClient(settings)
    model = settings.flash_model

    if args.story_id:
        story = await firestore.get_story(args.story_id)
        stories = [story] if story else []
    else:
        limit = args.limit if args.limit > 0 else 200
        stories, _total = await firestore.list_stories_by_empire(
            args.empire, limit=limit
        )
        if args.limit > 0:
            stories = stories[: args.limit]

    stories = [story for story in stories if story.generation_status == "published"]
    if not stories:
        print("No published stories found.")
        return 1

    print(f"Stories: {len(stories)}; model: {model}")
    print(f"Mode: {'APPLY' if args.apply else 'DRY RUN'}")

    written = 0
    skipped = 0
    failed = 0
    for index, story in enumerate(stories, start=1):
        if should_skip(story, force=args.force):
            skipped += 1
            print(
                f"[{index}/{len(stories)}] {story.title} ({story.id}): skipped, "
                f"{len(story.reader_qa_starters)} starters already present"
            )
            continue

        starters = await generate_starters(gemini, story, model=model)
        if not starters:
            failed += 1
            print(
                f"[{index}/{len(stories)}] {story.title} ({story.id}): "
                "no usable starters, skipping"
            )
            continue

        if args.apply:
            await firestore.update_story(story.id, {"reader_qa_starters": starters})
            written += 1
        print(
            f"[{index}/{len(stories)}] {story.title} ({story.id}): "
            f"{'wrote' if args.apply else 'would write'} {len(starters)} starters"
        )
        for starter in starters:
            print(f"    - {starter}")

    print(f"\nWritten: {written}; skipped: {skipped}; failed: {failed}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
