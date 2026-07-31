"""Tests for the remaster-stories job (surgical line-edit of live stories)."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest

from app.jobs import remaster_stories as job
from app.models.page import Page
from app.models.story import Story
from app.pipeline.prompts import (
    BANNED_PHRASE_MICRO_EDIT_SYSTEM,
    REMASTER_PHRASE_VARIATION_SYSTEM,
)

_PAGE_TEXT_RE = re.compile(
    r"PAGE TEXT:\n(.*)\n\nReturn the full corrected page text as plain text\.",
    re.DOTALL,
)


def _extract_page_text(user_prompt: str) -> str:
    match = _PAGE_TEXT_RE.search(user_prompt)
    assert match, user_prompt
    return match.group(1)


def _story(
    story_id: str,
    empire_id: str,
    title: str,
    pages: list[Page],
    *,
    status: str = "published",
) -> Story:
    return Story(
        id=story_id,
        empire_id=empire_id,
        title=title,
        subtitle="A subtitle",
        summary="A test summary.",
        pages=pages,
        generation_status=status,
    )


class FakeFirestore:
    def __init__(self, stories_by_empire: dict[str, list[Story]]) -> None:
        self.stories_by_empire = stories_by_empire
        self.update_story_calls: list[tuple[str, dict[str, Any]]] = []

    async def list_stories_by_empire(
        self,
        empire_id: str,
        limit: int = 100,
        offset: int = 0,
        include_retired: bool = False,
    ) -> tuple[list[Story], int]:
        stories = self.stories_by_empire.get(empire_id, [])
        return stories, len(stories)

    async def update_story(self, story_id: str, data: dict[str, Any]) -> None:
        self.update_story_calls.append((story_id, dict(data)))


class FakeLLM:
    """Stands in for ``nodes._generate_text_model``: records every call and
    delegates the edited text to a test-supplied responder."""

    def __init__(self, responder: Callable[..., str]) -> None:
        self.calls: list[dict[str, Any]] = []
        self._responder = responder

    async def __call__(self, **kwargs: Any) -> str:
        self.calls.append(kwargs)
        page_content = _extract_page_text(kwargs["user_prompt"])
        return self._responder(
            system_prompt=kwargs["system_prompt"], page_content=page_content
        )


def _swap_responder(replacements: dict[str, str]) -> Callable[..., str]:
    """Case-insensitive literal-phrase swap, longest phrase first so a long
    match is replaced whole rather than fragmented by a shorter overlap."""

    def _respond(*, system_prompt: str, page_content: str) -> str:
        edited = page_content
        for phrase in sorted(replacements, key=len, reverse=True):
            edited = re.sub(
                re.escape(phrase), replacements[phrase], edited, flags=re.IGNORECASE
            )
        return edited

    return _respond


def _setup(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    fake_fs: FakeFirestore,
    fake_llm: FakeLLM,
) -> Path:
    monkeypatch.setattr(job, "FirestoreService", lambda *_a, **_kw: fake_fs)
    monkeypatch.setattr(job, "_generate_text_model", fake_llm)
    report_path = tmp_path / "report.json"
    monkeypatch.setenv("JOB_REPORT_PATH", str(report_path))
    monkeypatch.setenv("JOB_EMPIRE_IDS", "chola-empire")
    monkeypatch.delenv("JOB_APPLY", raising=False)
    monkeypatch.delenv("JOB_STORY_IDS", raising=False)
    return report_path


_BUSTLING_PAGE = (
    "The bustling market square filled with vendors calling prices "
    "as Meena counted her coins twice before buying rice for supper."
)


# ---------------------------------------------------------------------------
# Test 1 -- report-only run detects a banned phrase and records the edit
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_report_only_detects_banned_phrase_and_records_edit(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    story = _story(
        "s1",
        "chola-empire",
        "The Bronze Coin",
        [Page(number=1, content=_BUSTLING_PAGE)],
    )
    fake_fs = FakeFirestore({"chola-empire": [story]})
    fake_llm = FakeLLM(_swap_responder({"bustling": "busy"}))
    report_path = _setup(monkeypatch, tmp_path, fake_fs, fake_llm)

    exit_code = await job.main()

    assert exit_code == 0
    assert fake_fs.update_story_calls == []

    report = json.loads(report_path.read_text())
    assert len(report["stories"]) == 1
    pages_edited = report["stories"][0]["pages_edited"]
    assert len(pages_edited) == 1
    assert pages_edited[0]["outcome"] == "edited"
    assert pages_edited[0]["defect_classes"] == ["banned_phrase"]
    assert "bustling" in pages_edited[0]["phrases_targeted"]
    assert report["totals"]["pages_edited"] == 1


# ---------------------------------------------------------------------------
# Test 2 -- apply run persists the edited page and recomputes word_count
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_apply_run_persists_edited_page_and_recomputes_word_count(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    story = _story(
        "s1",
        "chola-empire",
        "The Bronze Coin",
        [Page(number=1, content=_BUSTLING_PAGE)],
    )
    fake_fs = FakeFirestore({"chola-empire": [story]})
    fake_llm = FakeLLM(_swap_responder({"bustling": "busy"}))
    _setup(monkeypatch, tmp_path, fake_fs, fake_llm)
    monkeypatch.setenv("JOB_APPLY", "1")

    exit_code = await job.main()

    assert exit_code == 0
    assert len(fake_fs.update_story_calls) == 1
    story_id, payload = fake_fs.update_story_calls[0]
    assert story_id == "s1"
    edited_page = payload["pages"][0]
    assert "bustling" not in edited_page["content"].lower()
    assert "busy market square" in edited_page["content"].lower()
    assert edited_page["word_count"] == len(edited_page["content"].split())
    assert isinstance(payload["updated_at"], datetime)


# ---------------------------------------------------------------------------
# Test 3 -- regression guard: phrase still present keeps the original page
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_regression_guard_keeps_original_when_phrase_still_present(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    story = _story(
        "s1",
        "chola-empire",
        "The Bronze Coin",
        [Page(number=1, content=_BUSTLING_PAGE)],
    )
    fake_fs = FakeFirestore({"chola-empire": [story]})
    # Edits something else but leaves "bustling" in place -- count unchanged.
    fake_llm = FakeLLM(
        lambda *, system_prompt, page_content: page_content.replace(
            "twice", "two times"
        )
    )
    report_path = _setup(monkeypatch, tmp_path, fake_fs, fake_llm)

    exit_code = await job.main()

    assert exit_code == 0
    report = json.loads(report_path.read_text())
    pages_edited = report["stories"][0]["pages_edited"]
    assert pages_edited[0]["outcome"] == "kept_original"
    assert "phrase_not_reduced" in pages_edited[0]["reason"]
    assert fake_fs.update_story_calls == []


# ---------------------------------------------------------------------------
# Test 4 -- length guard: an edit under 80% of the original length is rejected
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_length_guard_keeps_original_when_edit_is_too_short(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    story = _story(
        "s1",
        "chola-empire",
        "The Bronze Coin",
        [Page(number=1, content=_BUSTLING_PAGE)],
    )
    fake_fs = FakeFirestore({"chola-empire": [story]})
    fake_llm = FakeLLM(lambda *, system_prompt, page_content: "Meena left.")
    report_path = _setup(monkeypatch, tmp_path, fake_fs, fake_llm)

    exit_code = await job.main()

    assert exit_code == 0
    report = json.loads(report_path.read_text())
    pages_edited = report["stories"][0]["pages_edited"]
    assert pages_edited[0]["outcome"] == "kept_original"
    assert "word_count_out_of_bounds" in pages_edited[0]["reason"]
    assert fake_fs.update_story_calls == []


# ---------------------------------------------------------------------------
# Test 5 -- JOB_STORY_IDS filter processes only the named story
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_story_ids_filter_only_processes_named_story(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    story1 = _story(
        "s1", "chola-empire", "Story One", [Page(number=1, content=_BUSTLING_PAGE)]
    )
    story2 = _story(
        "s2",
        "chola-empire",
        "Story Two",
        [
            Page(
                number=1,
                content="A quiet evening by the river with nothing amiss here today.",
            )
        ],
    )
    fake_fs = FakeFirestore({"chola-empire": [story1, story2]})
    fake_llm = FakeLLM(_swap_responder({"bustling": "busy"}))
    report_path = _setup(monkeypatch, tmp_path, fake_fs, fake_llm)
    monkeypatch.setenv("JOB_STORY_IDS", "s1")

    exit_code = await job.main()

    assert exit_code == 0
    report = json.loads(report_path.read_text())
    story_ids = {s["story_id"] for s in report["stories"]}
    assert story_ids == {"s1"}


# ---------------------------------------------------------------------------
# Test 6 -- a repeated anchor phrase triggers the variation prompt per page
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_repeated_phrase_triggers_variation_prompt_not_banned_prompt(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    anchor = "stone ledge near the temple steps"
    page1 = Page(
        number=1,
        content=(
            f"Maya climbed the {anchor} at dawn, watching gulls circle the "
            "harbor below her bare feet."
        ),
    )
    page2 = Page(
        number=2,
        content=(
            f"By noon Maya returned to the {anchor}, her basket heavy with "
            "ripe mangoes from the grove."
        ),
    )
    page3 = Page(
        number=3,
        content=(
            f"That night Maya sat alone on the {anchor}, listening to drums "
            "from the village square below."
        ),
    )
    story = _story("s1", "chola-empire", "The Harbor Watch", [page1, page2, page3])
    fake_fs = FakeFirestore({"chola-empire": [story]})
    fake_llm = FakeLLM(_swap_responder({anchor: "harbor step below the old shrine"}))
    report_path = _setup(monkeypatch, tmp_path, fake_fs, fake_llm)

    exit_code = await job.main()

    assert exit_code == 0
    assert len(fake_llm.calls) == 3
    assert all(
        call["system_prompt"] == REMASTER_PHRASE_VARIATION_SYSTEM
        for call in fake_llm.calls
    )
    assert not any(
        call["system_prompt"] == BANNED_PHRASE_MICRO_EDIT_SYSTEM
        for call in fake_llm.calls
    )

    report = json.loads(report_path.read_text())
    pages_edited = report["stories"][0]["pages_edited"]
    assert len(pages_edited) == 3
    for page_report in pages_edited:
        assert page_report["outcome"] == "edited"
        assert page_report["defect_classes"] == ["repeated_phrase"]
