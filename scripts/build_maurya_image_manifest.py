#!/usr/bin/env python3
"""Build generation prompts and a publish manifest from Maurya's Luna image plan."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "data/agent_stories/maurya/IMAGE_PLAN.json"
IMAGE_ROOT = ROOT / ".review/maurya-openai-images"
OUTPUT = ROOT / ".review/maurya-openai-images/manifest.json"


STYLE = (
    "Portrait 3:4 middle-grade historical storybook illustration. Clearly illustrated, "
    "non-photorealistic children's-book art: simplified friendly faces, gently exaggerated "
    "proportions, clean dark ink outlines, flat matte gouache color blocks, subtle watercolor "
    "paper grain, and a limited warm earth palette with one cool accent. Deliberately avoid "
    "photographic or cinematic realism, realistic skin pores, hyper-detailed muscles, and any "
    "real-person likeness."
)


def _prompt(image: dict[str, object]) -> str:
    characters = "; ".join(
        f"{item['name']}: {item['age_gender_role']}"
        for item in image["characters"]  # type: ignore[index]
    )
    props = ", ".join(image["required_props"])  # type: ignore[arg-type]
    avoid = ", ".join(image["avoid"])  # type: ignore[arg-type]
    return (
        f"{STYLE} Scene: {image['scene_summary']} Characters: {characters}. "
        f"Required action: {image['required_action']} Setting: {image['setting']}. "
        f"Must clearly include: {props}. Period-accurate Maurya clothing, architecture, tools, "
        "and materials. Compose a readable story moment rather than a posed group. "
        f"Avoid: {avoid}; real-person likenesses; generic people standing around an object; "
        "graphic injury; religious or political sensationalism; anachronisms; readable writing; "
        "text, captions, borders, logos, and watermarks."
    )


def build(*, allow_missing: bool) -> list[dict[str, object]]:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    if plan["total_stories"] != 20 or plan["images_per_story"] != 2:
        raise ValueError("Maurya image plan must contain 20 stories and two images per story")

    entries: list[dict[str, object]] = []
    for story in plan["stories"]:
        images = story["images"]
        if len(images) != 2:
            raise ValueError(f"{story['story_id']} must contain exactly two image scenes")
        for slot, image in enumerate(images, start=1):
            page = int(image["page_number"])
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
                    "prompt": _prompt(image),
                    "alt_text": image["scene_summary"],
                    "description": (
                        f"Storybook illustration for page {page} of {story['title']}: "
                        f"{image['scene_summary']}"
                    ),
                }
            )

    if len(entries) != 40:
        raise ValueError(f"Expected 40 image entries, found {len(entries)}")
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
