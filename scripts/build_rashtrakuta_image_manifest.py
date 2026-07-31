#!/usr/bin/env python3
"""Build prompts and a 50-image publish manifest from Rashtrakuta's Luna plan."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "data/agent_stories/rashtrakuta/IMAGE_PLAN.json"
IMAGE_ROOT = ROOT / ".review/rashtrakuta-openai-images"
OUTPUT = IMAGE_ROOT / "manifest.json"

STYLE = (
    "Portrait 3:4 middle-grade historical storybook illustration. A playful cartooned "
    "interpretation of Raja Ravi Varma-inspired Indian color, drapery, and atmosphere, "
    "not a realistic painting. Use large expressive eyes, rounded simplified noses, "
    "softly exaggerated child-friendly proportions, minimal facial planes, flat matte "
    "skin color, clean ink contours, gouache and watercolor shapes, visible paper grain, "
    "and a warm limited palette with one cool accent. Every face must be visibly drawn, "
    "fictional, and cartoon-like rather than portrait-like. Avoid realistic facial "
    "anatomy, cinematic realism, realistic skin texture, glossy 3D rendering, and "
    "real-person likenesses."
)


def _prompt(image: dict[str, object], visual_identity: str) -> str:
    characters = "; ".join(
        f"{item['name']}: {item['age_gender_role']}"
        for item in image["characters"]  # type: ignore[index]
    )
    props = ", ".join(image["required_props"])  # type: ignore[arg-type]
    avoid = ", ".join(image["avoid"])  # type: ignore[arg-type]
    return (
        f"{STYLE} Scene: {image['scene_summary']} Stable visual identity: "
        f"{visual_identity} Characters: {characters}. Required action: "
        f"{image['required_action']} Setting: {image['setting']}. Must clearly include: "
        f"{props}. Period-grounded Rashtrakuta-era Deccan clothing, architecture, tools, "
        "transport, crafts, and materials. Show a readable story action, not a posed group. "
        f"Composition: {image['composition']} Avoid: {avoid}; photorealism; portrait-like "
        "faces; generic people standing around an object; graphic injury; religious or "
        "political sensationalism; anachronisms; readable writing; text, captions, borders, "
        "logos, and watermarks."
    )


def build(*, allow_missing: bool) -> list[dict[str, object]]:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    if not isinstance(plan, list) or len(plan) != 20:
        raise ValueError("Rashtrakuta image plan must contain exactly 20 stories")

    counts = sorted(len(story["images"]) for story in plan)
    if counts != ([2] * 10 + [3] * 10):
        raise ValueError("Plan must contain ten two-image and ten three-image stories")

    entries: list[dict[str, object]] = []
    for story in plan:
        pages: set[int] = set()
        for slot, image in enumerate(story["images"], start=1):
            page = int(image["page_number"])
            if page in pages:
                raise ValueError(f"{story['story_id']} repeats page {page}")
            pages.add(page)
            path = IMAGE_ROOT / story["story_id"] / f"page-{page}.png"
            if not allow_missing and (not path.is_file() or path.stat().st_size < 100_000):
                raise ValueError(f"Missing or undersized generated image: {path}")
            entries.append(
                {
                    "story_id": story["story_id"],
                    "title": story["title"],
                    "page_number": page,
                    "selection_slot": slot,
                    "file": str(path.relative_to(ROOT)),
                    "prompt": _prompt(image, story["visual_identity"]),
                    "alt_text": image["scene_summary"],
                    "description": (
                        f"Storybook illustration for page {page} of {story['title']}: "
                        f"{image['scene_summary']}"
                    ),
                    "visual_identity": story["visual_identity"],
                    "composition": image["composition"],
                }
            )

    if len(entries) != 50:
        raise ValueError(f"Expected 50 image entries, found {len(entries)}")
    return entries


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--allow-missing", action="store_true")
    parser.add_argument("--stdout", action="store_true")
    args = parser.parse_args()
    entries = build(allow_missing=args.allow_missing)
    payload = json.dumps(entries, ensure_ascii=False, indent=2)
    if args.stdout:
        print(payload)
        return
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(payload + "\n", encoding="utf-8")
    print(f"Wrote {len(entries)} entries to {OUTPUT}")


if __name__ == "__main__":
    main()
