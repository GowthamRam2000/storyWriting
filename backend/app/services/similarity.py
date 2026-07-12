"""Pure-python vector similarity helpers (no numpy dependency)."""

from __future__ import annotations

import math


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity between two vectors; 0.0 for empty/mismatched inputs."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


def max_similarity(
    candidate: list[float], corpus: list[list[float]]
) -> tuple[float, int]:
    """Return (best_score, index_in_corpus); (0.0, -1) for an empty corpus."""
    best_score, best_index = 0.0, -1
    for idx, vec in enumerate(corpus):
        score = cosine_similarity(candidate, vec)
        if score > best_score:
            best_score, best_index = score, idx
    return best_score, best_index
