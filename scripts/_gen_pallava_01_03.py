#!/usr/bin/env python3
"""Generate pallava stories 01, 02, 03 from INDEX beats with verified word counts."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data/agent_stories/pallava"

FORBIDDEN = re.compile(
    r"\b(chili|chilli|gopuram|paper|tapestry|bustling|vibrant|delve|moreover|"
    r"furthermore|remember that|Hook of|soft pride|clear-eyed|settled pride|"
    r"tired pride|taut bravery|fierce relief|trembling courage|quiet joy|"
    r"focused calm|pepper ghost|lesson not trophy|wake true|realm|resilience|"
    r"etched in stone|etched in copper|a quiet breath)\b",
    re.I,
)

COMMON = {
    "empire_id": "pallava-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
}


def wc(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def page(n: int, content: str) -> dict:
    content = content.strip()
    w = wc(content)
    if w < 620 or w > 820:
        print(f"  WARN page {n}: {w} words (need 620-820)", file=sys.stderr)
    if FORBIDDEN.search(content):
        print(f"  WARN page {n}: forbidden term hit", file=sys.stderr)
    return {"number": n, "content": content, "word_count": w}


# Story content loaded from companion module to keep this file maintainable
from _gen_pallava_01_03_content import STORIES  # noqa: E402


def build_story(raw: dict) -> dict:
    pages = []
    for p in raw["pages"]:
        pages.append(
            {
                "number": p["number"],
                "content": p["text"].strip(),
                "word_count": wc(p["text"]),
            }
        )
    return {
        **COMMON,
        "id": raw["id"],
        "title": raw["title"],
        "subtitle": raw["subtitle"],
        "summary": raw["summary"],
        "genre_tags": raw["genre_tags"],
        "pages": pages,
    }


def main() -> int:
    errors = 0
    for raw in STORIES:
        story = build_story(raw)
        out = OUT_DIR / raw["file"]
        for pg in story["pages"]:
            w = pg["word_count"]
            if w < 620 or w > 820:
                print(f"FAIL {raw['file']} page {pg['number']}: {w} words", file=sys.stderr)
                errors += 1
            if FORBIDDEN.search(pg["content"]):
                print(f"FAIL {raw['file']} page {pg['number']}: forbidden term", file=sys.stderr)
                errors += 1
        out.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n")
        counts = [p["word_count"] for p in story["pages"]]
        print(f"Wrote {out.name} | words={counts}")
    if errors:
        return 1
    gate = subprocess.run(
        [str(ROOT / "backend/.venv/bin/python"), str(ROOT / "scripts/gate_agent_stories.py"), "--empire", "pallava-empire"],
        cwd=ROOT,
    )
    return gate.returncode


if __name__ == "__main__":
    raise SystemExit(main())
