"""Per-story self-check for agent-story packs (written for Kakatiya, reused since).

Writers run this on their own file before reporting. It recounts words, then
prints two lists. ERRORS are facts about the file (wrong-period objects, outline
labels, image fields, a truncated page) and fail the check. NOTES are matters of
craft (rhythm, repeated phrases, the ending); they never fail it, because a
writer who edits to clear them pads and flattens the prose. Reread the passage
and change it only if it reads better changed.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_LONG_SENTENCE_SHARE = 0.08
MAX_NARRATION_ONE_LINERS_PER_PAGE = 2

BANNED = [
    r"\btapestry\b", r"\bdelve", r"\bembark", r"\bin the heart of\b", r"\bnestled\b",
    r"\bbustling\b", r"\bvibrant\b", r"\btestament to\b", r"\bbeacon of\b", r"\bresilien",
    r"\bluminous\b", r"\brealm\b", r"\bpoignant\b", r"\bsymphony of\b", r"\bcascade of\b",
    r"\bmoreover\b", r"\bfurthermore\b", r"\badditionally\b", r"\bundoubtedly\b",
    r"\bwhimsical\b", r"\bmetropolis\b", r"\bit wasn't just\b", r"\bfor the first time\b",
    r"\bits own kind of\b", r"\bnot the same as\b",
    r"\b[0-9,]+\s+degrees?\b", r"\betching\b", r"\btelescope\b", r"\bmagnifying glass\b",
    r"\bclockwork\b", r"\bmicroscope\b", r"\bchemical (?:reaction|process|mix)\b", r"\bacid\b",
    r"\b(?:nervous|gentle|trembling|taut|fierce|soft|quiet|tired|clear-eyed|settled|focused)"
    r"\s+(?:courage|bravery|pride|calm|relief|joy)\b",
    r"said, (?:his|her|their) voice\b",
]
OUTLINE_LABELS = r"\b(?:beat|hook_out|must_include|conflict_engine|dialogue_friction):"
ENDING_WORDS = r"\b(?:warm|smooth|worn|keepsake|souvenir|sunlight|nodded)\b"
# Habits a cold reader found repeated across the Kakatiya shelf; later packs must not add to them.
SHELF_PACKS = {"satavahana-empire", "hoysala-empire", "delhi-sultanate", "sikh-empire", "mysore-kingdom"}
SHELF_LAST_SENTENCE = r"\b(?:nobody|no one)\b"
SHELF_ONCE = [
    r"\bfor a long time\b", r"\bthat was all\b", r"\bdid not shout\b", r"\bnobody laughed\b",
    r"\bdid not scold\b", r"\bsaid nothing\b",
]
SHELF_NEVER = [r"\bjaggery\b", r"\bgoats?\b", r"\bladle\b", r"\btally[- ]stick\b", r"\bwater[- ]carrier\b"]
DETECTORS = (
    "find_youth_authority_reward", "find_modern_voice_issues", "find_repeated_phrases",
    "find_ai_prose_issues", "find_awkward_generated_diction", "find_dialogue_tag_tics",
    "find_echoed_image_motifs", "find_explanation_density_issues", "find_stock_idioms",
    "find_teen_clarity_issues",
)


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def words(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"”’'])\s+", text)
    return [s for s in parts if words(s) > 0]


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: kakatiya_self_check.py <story.json>")
        return 2
    path = Path(sys.argv[1])
    data = json.loads(path.read_text())
    pages = data["pages"]
    problems: list[str] = []
    notes: list[str] = []
    gate = _load("gate_agent_stories", ROOT / "scripts" / "gate_agent_stories.py")

    if not 6 <= len(pages) <= 8:
        problems.append(f"page count {len(pages)} outside 6-8")
    for i, page in enumerate(pages, 1):
        text = page["content"]
        page["number"] = i
        page["word_count"] = words(text)
        if not gate.MIN_WORDS <= page["word_count"] <= gate.MAX_WORDS:
            problems.append(
                f"page {i}: {page['word_count']} words, outside {gate.MIN_WORDS}-{gate.MAX_WORDS}; "
                "move the page break, do not pad"
            )
        if any(k.startswith("image") for k in page):
            problems.append(f"page {i}: remove image fields")
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        if len(paragraphs) < 6:
            notes.append(f"page {i}: only {len(paragraphs)} paragraphs; separate with blank lines")
        if not re.search(r"[\"“]", text):
            notes.append(f"page {i}: no dialogue")
        one_liners = [
            p for p in paragraphs
            if not re.search(r"[\"“]", p) and len(sentences(p)) == 1
        ]
        if len(one_liners) > MAX_NARRATION_ONE_LINERS_PER_PAGE:
            notes.append(
                f"page {i}: {len(one_liners)} one-sentence narration paragraphs "
                f"(usually {MAX_NARRATION_ONE_LINERS_PER_PAGE} or fewer): {one_liners[0][:60]!r}"
            )
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

    full = "\n\n".join(p["content"] for p in pages)
    all_sentences = sentences(full)
    long_ones = [s for s in all_sentences if words(s) >= 45]
    if len(long_ones) > MAX_LONG_SENTENCE_SHARE * len(all_sentences):
        notes.append(
            f"{len(long_ones)} of {len(all_sentences)} sentences are 45+ words: "
            f"{long_ones[0][:80]!r}"
        )

    # Each pack's period bans live in the gate; fall back to Kakatiya for older files.
    empire_meta = gate.EMPIRE_META.get(data.get("empire_id"), gate.EMPIRE_META["kakatiya-dynasty"])
    forbidden = list(empire_meta["extra_forbidden"])
    case_sensitive = {r"\bSir\b", r"\bMrs\b", r"\bMr\b", r"\bCaptain\b", r"\bHindu\b"}
    for pattern in forbidden + [OUTLINE_LABELS]:
        flags = 0 if pattern in case_sensitive else re.I
        match = re.search(pattern, full, flags)
        if match:
            problems.append(f"forbidden: {match.group(0)!r}")
    for pattern in BANNED:
        match = re.search(pattern, full, re.I)
        if match:
            notes.append(f"stock phrase: {match.group(0)!r}")

    ending = re.search(ENDING_WORDS, pages[-1]["content"][-900:], re.I)
    if ending:
        notes.append(f"Ending Test: {ending.group(0)!r} in the closing lines of the last page")

    if data.get("empire_id") in SHELF_PACKS:
        last = sentences(pages[-1]["content"])[-1]
        if re.search(SHELF_LAST_SENTENCE, last, re.I):
            notes.append(f"shelf: last sentence leans on 'nobody/no one': {last[:70]!r}")
        for pattern in SHELF_ONCE:
            hits = re.findall(pattern, full, re.I)
            if len(hits) > 1:
                notes.append(f"shelf: {hits[0]!r} used {len(hits)} times")
        for pattern in SHELF_NEVER:
            match = re.search(pattern, full, re.I)
            if match:
                notes.append(f"shelf: {match.group(0)!r} is already common in the library")

    quality = _load("story_quality", ROOT / "backend" / "app" / "pipeline" / "story_quality.py")
    for name in DETECTORS:
        result = getattr(quality, name)(full)
        hard = result.get("hard", result) if isinstance(result, dict) else result
        if hard:
            notes.append(f"{name}: {hard}")

    for note in notes:
        print("  note:", note)
    if problems:
        print("SELF-CHECK FAIL:", path.name)
        for problem in problems:
            print("  -", problem)
        return 1
    print("SELF-CHECK PASS:", path.name, [p["word_count"] for p in pages])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
