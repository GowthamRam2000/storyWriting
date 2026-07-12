"""Tests for cosine-similarity helpers and the story-memory fingerprint key."""

from __future__ import annotations

import pytest

from app.pipeline.story_quality import fingerprint_for
from app.services.similarity import cosine_similarity, max_similarity


def test_cosine_similarity_identical_vectors_is_one() -> None:
    assert cosine_similarity([1.0, 2.0, 3.0], [1.0, 2.0, 3.0]) == pytest.approx(1.0)


def test_cosine_similarity_orthogonal_vectors_is_zero() -> None:
    assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)


def test_cosine_similarity_empty_or_mismatched_returns_zero() -> None:
    assert cosine_similarity([], [1.0, 2.0]) == 0.0
    assert cosine_similarity([1.0, 2.0], []) == 0.0
    assert cosine_similarity([1.0, 2.0], [1.0, 2.0, 3.0]) == 0.0


def test_max_similarity_returns_best_score_and_index() -> None:
    candidate = [1.0, 0.0]
    corpus = [[0.0, 1.0], [0.5, 0.5], [1.0, 0.0]]

    score, index = max_similarity(candidate, corpus)

    assert index == 2
    assert score == pytest.approx(1.0)


def test_max_similarity_empty_corpus_returns_no_match() -> None:
    assert max_similarity([1.0, 0.0], []) == (0.0, -1)


def test_fingerprint_for_normalizes_whitespace_and_case() -> None:
    a = fingerprint_for(
        role="  Bronze  Apprentice ",
        conflict_engine="False Accusation",
        resolution_mode="Public   Proof",
    )
    b = fingerprint_for(
        role="bronze apprentice",
        conflict_engine="false accusation",
        resolution_mode="public proof",
    )

    assert a == b == "bronze apprentice|false accusation|public proof"


def test_fingerprint_for_handles_empty_fields() -> None:
    assert fingerprint_for(role="", conflict_engine="", resolution_mode="") == "||"
