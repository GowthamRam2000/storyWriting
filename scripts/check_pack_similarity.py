#!/usr/bin/env python3
"""Fail a story pack that tells the same story more than once.

Detector-based craft gates catch tics and banned phrases, but they cannot see
the failure that matters most at pack scale: twenty stories built on one spine.
This measures it. Every pair of stories in a pack is compared by tf-idf cosine
over content words; a pack is flagged when any pair is too close or when the
pack's average pair is too close.

Thresholds are calibrated with --calibrate across the eight existing packs,
which sit at 0.109-0.149 mean and 0.205-0.347 max once idf is pooled (pass every
pack via --background, or scores are not comparable across pack sizes).

This is a BACKSTOP, not the real control. It reads vocabulary, so it under-reads
a pack whose stories share one spine but differ in their nouns: six stories about
a disputed count in a ballot pot, a copper plate, a cargo hold, a pearl camp, a
river survey and a ship's hold score as merely "high normal". The control that
catches that lives in the pack INDEX, which must vary conflict engine,
protagonist role and moral shape story by story. Use this to catch what the
INDEX discipline missed.

Usage:
  backend/.venv/bin/python scripts/check_pack_similarity.py --dir data/agent_stories/chola
  backend/.venv/bin/python scripts/check_pack_similarity.py --dir <d> --mean-max 0.16 --pair-max 0.28
  backend/.venv/bin/python scripts/check_pack_similarity.py --calibrate <dirA> <dirB> ...
"""

from __future__ import annotations

import argparse
import collections
import itertools
import json
import math
import re
from pathlib import Path

MEAN_MAX = 0.150
PAIR_MAX = 0.320

_STOP = frozenset(
    [
        "the",
        "a",
        "an",
        "and",
        "or",
        "but",
        "of",
        "in",
        "on",
        "to",
        "for",
        "with",
        "at",
        "by",
        "from",
        "as",
        "is",
        "was",
        "were",
        "be",
        "been",
        "being",
        "it",
        "its",
        "he",
        "she",
        "they",
        "them",
        "his",
        "her",
        "their",
        "you",
        "your",
        "i",
        "me",
        "my",
        "we",
        "our",
        "not",
        "no",
        "so",
        "then",
        "than",
        "that",
        "this",
        "these",
        "those",
        "there",
        "here",
        "had",
        "has",
        "have",
        "do",
        "did",
        "does",
        "said",
        "say",
        "says",
        "will",
        "would",
        "can",
        "could",
        "should",
        "what",
        "when",
        "where",
        "who",
        "whom",
        "which",
        "while",
        "into",
        "out",
        "up",
        "down",
        "over",
        "under",
        "after",
        "before",
        "again",
        "more",
        "most",
        "some",
        "any",
        "all",
        "each",
        "other",
        "one",
        "two",
        "three",
        "four",
        "five",
        "six",
        "seven",
        "eight",
        "nine",
        "ten",
    ]
)


def _load(directory: Path) -> list[tuple[str, str]]:
    """Return (title, full text) for every story JSON in a directory."""
    out = []
    for path in sorted(directory.glob("*.json")):
        if path.name in {"QUALITY_REPORT.json"}:
            continue
        data = json.loads(path.read_text())
        # Pack directories also hold reports and manifests; only story documents
        # have a page array.
        if not isinstance(data, dict):
            continue
        pages = data.get("pages")
        if not pages or not isinstance(pages, list):
            continue
        out.append(
            (
                data.get("title", path.stem),
                " ".join(page["content"] for page in pages),
            )
        )
    return out


def _bag(text: str) -> collections.Counter:
    return collections.Counter(
        word
        for word in re.findall(r"[a-z']+", text.lower())
        if word not in _STOP and len(word) > 3
    )


def _vectors(
    texts: list[str], background: list[str] | None = None
) -> list[dict[str, float]]:
    """Vectorise a pack, deriving idf from a background corpus when given.

    Deriving idf from the pack alone makes the score depend on pack size: with
    six stories a word in two of them looks far rarer than the same word in two
    of twenty, so small packs score as more self-similar no matter what they
    contain. Pooling other packs for the idf term makes scores comparable
    across packs of different sizes.
    """
    bags = [_bag(t) for t in texts]
    idf_bags = bags + [_bag(t) for t in (background or [])]
    doc_freq: collections.Counter = collections.Counter()
    for bag in idf_bags:
        for word in bag:
            doc_freq[word] += 1
    total = len(idf_bags)
    vectors = []
    for bag in bags:
        # Words seen in only one document across the whole corpus carry no
        # similarity signal and would let a pack hide behind its proper nouns.
        raw = {
            word: (1 + math.log(count)) * math.log(total / doc_freq[word])
            for word, count in bag.items()
            if doc_freq[word] >= 2
        }
        norm = math.sqrt(sum(v * v for v in raw.values())) or 1.0
        vectors.append({k: v / norm for k, v in raw.items()})
    return vectors


def _cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(weight * b.get(word, 0.0) for word, weight in a.items())


def analyse(directory: Path, background_dirs: list[Path] | None = None):
    stories = _load(directory)
    if len(stories) < 2:
        raise SystemExit(f"{directory}: need at least 2 stories, found {len(stories)}")
    background: list[str] = []
    for other in background_dirs or []:
        if other.resolve() == directory.resolve():
            continue
        background.extend(text for _, text in _load(other))
    vectors = _vectors([text for _, text in stories], background)
    pairs = [
        (_cosine(vectors[i], vectors[j]), stories[i][0], stories[j][0])
        for i, j in itertools.combinations(range(len(stories)), 2)
    ]
    pairs.sort(reverse=True)
    mean = sum(score for score, _, _ in pairs) / len(pairs)
    return stories, pairs, mean


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", help="pack directory of story JSON")
    parser.add_argument("--calibrate", nargs="*", help="print stats for several packs")
    parser.add_argument("--mean-max", type=float, default=MEAN_MAX)
    parser.add_argument("--pair-max", type=float, default=PAIR_MAX)
    parser.add_argument("--top", type=int, default=8)
    parser.add_argument(
        "--background",
        nargs="*",
        default=[],
        help="other pack dirs pooled for idf so scores compare across pack sizes",
    )
    args = parser.parse_args()

    if args.calibrate:
        bg = [Path(p) for p in args.calibrate]
        print(f"{'pack':<28} {'n':>3} {'mean':>7} {'max':>7}")
        for raw in args.calibrate:
            directory = Path(raw)
            stories, pairs, mean = analyse(directory, bg)
            print(
                f"{directory.name:<28} {len(stories):>3} {mean:>7.3f} {pairs[0][0]:>7.3f}"
            )
        return 0

    if not args.dir:
        parser.error("give --dir or --calibrate")

    directory = Path(args.dir)
    stories, pairs, mean = analyse(directory, [Path(p) for p in args.background])

    print(f"pack: {directory}  stories={len(stories)}  pairs={len(pairs)}")
    print(f"mean pair similarity: {mean:.3f}  (limit {args.mean_max})")
    print(f"max  pair similarity: {pairs[0][0]:.3f}  (limit {args.pair_max})\n")
    print("closest pairs:")
    for score, left, right in pairs[: args.top]:
        marker = "  <-- OVER" if score > args.pair_max else ""
        print(f"  {score:.3f}  {left[:34]:36} | {right[:34]}{marker}")

    problems = []
    if mean > args.mean_max:
        problems.append(f"mean {mean:.3f} exceeds {args.mean_max}")
    over = [p for p in pairs if p[0] > args.pair_max]
    if over:
        problems.append(f"{len(over)} pair(s) exceed {args.pair_max}")

    if problems:
        print("\nFAIL: " + "; ".join(problems))
        print(
            "The pack is telling one story more than once. Re-premise, don't re-edit."
        )
        return 1
    print("\nPASS: premise spread is within limits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
