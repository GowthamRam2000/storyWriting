# ruff: noqa: E402
"""Tests for scripts/polish_existing_stories.py pure helpers.

The script lives outside the backend package and inserts ``backend`` onto
``sys.path`` itself at import time; we additionally add the repo root so it
can be imported here as ``scripts.polish_existing_stories``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.models.page import Page
from app.models.story import Story
from scripts import polish_existing_stories as polish


def _args(**overrides: Any) -> argparse.Namespace:
    defaults = {
        "min_qa": 0.86,
        "min_literary": 0.86,
        "min_adversarial": 0.86,
        "max_score_drop": 0.03,
        "max_adversarial_drop": 0.02,
    }
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


def _original_story(page_count: int = 2) -> Story:
    return Story(
        id="story-1",
        empire_id="chola-empire",
        title="The Bronze Messenger",
        target_age=14,
        summary="A young apprentice carries a secret through Thanjavur.",
        pages=[
            Page(number=n, content=f"Original page {n} content here.")
            for n in range(1, page_count + 1)
        ],
        generation_status="published",
        qa_score=0.0,
    )


def _polished_state(page_count: int = 2, **overrides: Any) -> dict[str, Any]:
    state: dict[str, Any] = {
        "pages": [
            Page(number=n, content=f"Polished page {n} content here.")
            for n in range(1, page_count + 1)
        ],
        "content_valid": True,
        "content_report": {},
        "qa_passed": True,
        "qa_score": 0.90,
        "literary_score": 0.90,
        "adversarial_score": 0.90,
        "adversarial_report": {},
    }
    state.update(overrides)
    return state


def test_compare_scores_ignores_advisory_adversarial_passed_flag() -> None:
    original = _original_story(page_count=2)
    polished = _polished_state(
        page_count=2,
        adversarial_report={"passed": False},
    )

    result = polish._compare_scores(original, polished, _args())

    assert result.passed is True
    assert not any("did not pass" in issue for issue in result.issues)


def test_compare_scores_skips_numeric_adversarial_checks_when_unavailable() -> None:
    original = _original_story(page_count=2)
    polished = _polished_state(
        page_count=2,
        adversarial_score=0.0,
        adversarial_report={"adversarial_unavailable": True},
    )

    result = polish._compare_scores(original, polished, _args())

    assert not any(
        "adversarial score below minimum" in issue for issue in result.issues
    )
    assert not any("adversarial score" in issue for issue in result.issues)
    assert result.passed is True


def test_detect_structural_habits_flags_metronome_and_restated_stakes() -> None:
    repeated_sentence = "The bell remembers every hand that shaped it in the workshop."
    pages = [
        Page(
            number=1,
            content=f'"Listen," Meena said. {repeated_sentence} They walked on.',
        ),
        Page(number=2, content='"Wait," Arul said. A new furnace glowed nearby today.'),
        Page(
            number=3,
            content=f'"Careful," the sculptor warned. {repeated_sentence} Rain fell.',
        ),
        Page(
            number=4,
            content='"Quiet," Meena whispered. The river moved on past the quay.',
        ),
    ]

    notes = polish._detect_structural_habits(pages)

    assert any("Metronome Pages" in note for note in notes)
    assert any("Restated stakes / repeated line" in note for note in notes)


def test_detect_structural_habits_returns_empty_for_too_few_pages() -> None:
    pages = [
        Page(
            number=1,
            content='"Listen," Meena said. They walked toward the river together.',
        ),
        Page(
            number=2,
            content='"Wait," Arul replied. He looked back at the workshop door.',
        ),
    ]

    assert polish._detect_structural_habits(pages) == []
