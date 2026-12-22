#!/usr/bin/env python3
"""Show where a story pack repeats itself in voice, ending, plot or phrasing.

check_pack_similarity.py compares vocabulary, so it passes a pack in which five
children tell their stories in one voice, or eight endings turn on the same
kindness. Those repeats are decided in the plan, so this reads INDEX.yaml first
and the prose second.

Each INDEX story names its ``teller``, ``voice``, ``ending_move`` and ``turn``.
Run --plan before writing: a missing field or an over-used choice exits 1, while
changing it still costs one line. Without --plan the prose is read too. What it
prints about prose is a place to reread, never a failure, because a writer who
edits to clear a list flattens the story.

After an independent reader has read the final text, record that with --stamp;
publish_agent_stories.py then says which stories changed since they were read.

Usage:
  backend/.venv/bin/python scripts/check_pack_variety.py --dir data/agent_stories/<pack> --plan
  backend/.venv/bin/python scripts/check_pack_variety.py --dir data/agent_stories/<pack>
  backend/.venv/bin/python scripts/check_pack_variety.py --dir <pack> --stamp literary 01 05
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.pipeline.story_quality import story_text_sha  # noqa: E402

# Largest share of a pack that may use one choice.
TELLERS = {
    "third-past": 0.60,
    "third-present": 0.15,
    "first-child": 0.15,
    "first-adult": 0.20,
    "plural": 0.10,
    "object-or-animal": 0.10,
    "letter-or-document": 0.10,
}
# A fixed list, because a fresh label for every ending hides the ones that repeat.
ENDINGS = {
    "speaks-out": "somebody says what had to be said",
    "keeps-silent": "somebody kindly says nothing, or hides what they know",
    "misses-it": "somebody goes on with a habit or a wait for something gone",
    "changed-habit": "somebody behaves differently from now on",
    "repairs": "two people, or a person and a thing, are put right",
    "parting": "somebody leaves, or lets something go",
    "gives-up": "somebody spends or spoils something they prize",
    "passes-on": "the trick, the job or the trouble goes to the next person",
    "crowd-acts": "a group does one thing together",
    "joke-turn": "the last line is a comic turn of the plot",
    "left-open": "the last question is not answered",
    "found-out": "a fact comes to light and changes the story behind it",
}
ENDING_SHARE = 0.20
# A last page that replays the first is a fine shape until most of the pack has it.
CIRCLE_SHARE = 0.40
PLAN_FIELDS = ("teller", "voice", "ending_move", "turn")
PHRASE_WORDS = 4
PHRASE_STORIES = 3
NAME_USES = 3
# Words that carry no image; a phrase needs two others before it is worth noticing.
PLAIN = frozenset(
    "about after again another anything back been before began came come could didn't down "
    "each even ever every everybody everyone everything first found from gave goes going gone "
    "good hadn't have here into just know knew like little long looked made more much must "
    "never nobody nothing only other over people said same seen should some somebody someone "
    "something still than that that's their them then there there's these they they'd thing "
    "things think this those thought through time took until upon very want wanted wasn't "
    "well went were what when where which while with without would wouldn't your".split()
)


def cap(share: float, total: int) -> int:
    return max(1, math.ceil(share * total))


def plan_problems(stories: list[dict]) -> list[str]:
    problems = []
    for story in stories:
        missing = [f for f in PLAN_FIELDS if not str(story.get(f) or "").strip()]
        if missing:
            problems.append(f"{story.get('file')}: missing {', '.join(missing)}")
        teller = story.get("teller")
        if teller and teller not in TELLERS:
            problems.append(f"{story.get('file')}: unknown teller {teller!r}; use {', '.join(TELLERS)}")
        ending = story.get("ending_move")
        if ending and ending not in ENDINGS:
            problems.append(f"{story.get('file')}: unknown ending_move {ending!r}; use {', '.join(ENDINGS)}")
    total = len(stories)
    for field, limit_for in (
        ("teller", lambda v: TELLERS.get(v, 1.0)),
        ("ending_move", lambda _: ENDING_SHARE),
    ):
        users = defaultdict(list)
        for story in stories:
            if story.get(field):
                users[story[field]].append(str(story.get("file"))[:2])
        for value, files in users.items():
            limit = cap(limit_for(value), total)
            if len(files) > limit:
                problems.append(
                    f"{field} {value!r} is used by {len(files)} of {total} stories "
                    f"(at most {limit}): {', '.join(files)}"
                )
    circling = [str(s.get("file"))[:2] for s in stories if s.get("returns_to_start") is True]
    limit = cap(CIRCLE_SHARE, total) if total else 0
    if len(circling) > limit:
        problems.append(
            f"{len(circling)} of {total} endings return to page one "
            f"(at most {limit}): {', '.join(circling)}"
        )
    for field in ("voice", "turn"):
        seen = defaultdict(list)
        for story in stories:
            if story.get(field):
                seen[str(story[field]).strip().lower()].append(str(story.get("file"))[:2])
        problems += [f"same {field} in {', '.join(f)}: {v!r}" for v, f in seen.items() if len(f) > 1]
    return problems


def load_prose(directory: Path) -> dict[str, dict]:
    return {
        path.name: json.loads(path.read_text())
        for path in sorted(directory.glob("[0-9]*.json"))
    }


def _text(story: dict) -> str:
    return "\n\n".join(page["content"] for page in story["pages"])


def shared_phrases(prose: dict[str, dict]) -> list[tuple[str, list[str]]]:
    """Phrases that several stories lean on, longest-shared first."""
    where = defaultdict(set)
    for name, story in prose.items():
        for sentence in re.split(r"[.!?;:\n\"]+", _text(story).lower()):
            words = re.findall(r"[a-z']+", sentence)
            for i in range(len(words) - PHRASE_WORDS + 1):
                phrase = words[i : i + PHRASE_WORDS]
                if sum(len(w) > 3 and w not in PLAIN for w in phrase) >= 2:
                    where[" ".join(phrase)].add(name[:2])
    hits = [(p, sorted(f)) for p, f in where.items() if len(f) >= PHRASE_STORIES]
    return sorted(hits, key=lambda h: (-len(h[1]), h[0]))


def shared_names(prose: dict[str, dict]) -> list[tuple[str, list[str]]]:
    """Capitalised words used often in more than one story: people, animals, places."""
    owners = defaultdict(set)
    for name, story in prose.items():
        text = _text(story)
        midsentence = Counter(re.findall(r"(?<=[a-z,] )[A-Z][a-z]{2,}\b", text))
        lower = set(re.findall(r"\b[a-z]+\b", text))
        for word, uses in midsentence.items():
            if uses >= NAME_USES and word.lower() not in lower:
                owners[word].add(name[:2])
    return sorted((p, sorted(f)) for p, f in owners.items() if len(f) > 1)


def stale_reviews(prose: dict[str, dict]) -> dict[str, list[str]]:
    """Review kinds that do not cover each story's current text."""
    out = {}
    for name, story in prose.items():
        sha = story_text_sha(story["pages"])
        reviews = story.get("reviews") or {}
        stale = [
            kind
            for kind in ("literary", "historical")
            if (reviews.get(kind) or {}).get("text_sha") != sha
        ]
        if stale:
            out[name] = stale
    return out


def stamp(directory: Path, kind: str, prefixes: list[str]) -> int:
    for prefix in prefixes:
        matches = sorted(directory.glob(f"{prefix}_*.json"))
        if len(matches) != 1:
            print(f"{prefix}: expected one story file, found {len(matches)}")
            return 1
        story = json.loads(matches[0].read_text())
        review = story.setdefault("reviews", {}).setdefault(kind, {})
        review["text_sha"] = story_text_sha(story["pages"])
        matches[0].write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n")
        print(f"{kind} review now covers the current text of {matches[0].name}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", required=True, type=Path)
    parser.add_argument("--plan", action="store_true", help="check INDEX.yaml only, before writing")
    parser.add_argument("--stamp", nargs="+", metavar=("KIND", "NN"), help="literary|historical, then story numbers")
    args = parser.parse_args()

    if args.stamp:
        kind, *prefixes = args.stamp
        if kind not in {"literary", "historical"} or not prefixes:
            parser.error("--stamp needs literary or historical, then at least one story number")
        return stamp(args.dir, kind, prefixes)

    stories = yaml.safe_load((args.dir / "INDEX.yaml").read_text()).get("stories") or []
    problems = plan_problems(stories)
    print(f"plan: {args.dir.name}, {len(stories)} stories")
    for field in ("teller", "ending_move"):
        counts = Counter(s.get(field) for s in stories if s.get(field))
        print(f"  {field}: " + ", ".join(f"{v} {n}" for v, n in counts.most_common()))
    for problem in problems:
        print("  -", problem)
    unmarked = [str(s.get("file"))[:2] for s in stories if not isinstance(s.get("returns_to_start"), bool)]
    if unmarked:
        print(f"  note: returns_to_start is not set for {', '.join(unmarked)}")

    if not args.plan:
        prose = load_prose(args.dir)
        for phrase, files in shared_phrases(prose)[:25]:
            print(f"  note: {len(files)} stories say {phrase!r}: {', '.join(files)}")
        for person, files in shared_names(prose):
            print(f"  note: {person} (a name or place) is used in {', '.join(files)}")
        for kind in ("literary", "historical"):
            stale = [name[:2] for name, kinds in stale_reviews(prose).items() if kind in kinds]
            if stale:
                print(f"  note: no {kind} review covers the current text of {', '.join(stale)}")

    print("PLAN FAIL" if problems else "PLAN PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
