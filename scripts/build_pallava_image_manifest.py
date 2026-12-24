#!/usr/bin/env python3
"""Build compact OpenAI illustration prompts for the Pallava agent stories."""

from __future__ import annotations

import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
STORY_DIR = ROOT / "data" / "agent_stories" / "pallava"
OUTPUT_DIR = ROOT / ".review" / "pallava-openai-images"
TARGET_PAGES = (1, 3, 6)

STYLE = """Visibly cartooned 2D historical children's-book illustration for readers age 10-15. Use friendly simplified South Indian character designs, gently exaggerated head-and-hand proportions, rounded graphic facial features, clean hand-inked outlines, broad matte gouache color shapes, restrained watercolor paper texture, and readable expressive poses. Keep anatomy and surfaces deliberately stylized and flat. Absolutely no photorealism, painterly realism, cinematic realism, 3D rendering, realistic skin or muscle detail, skin pores, facial resemblance to a real person, or celebrity likeness. Period-appropriate Pallava-era Tamil South India only. No modern objects, no printed text, no captions, no watermark, no logo, no graphic injury. Portrait 3:4 composition, one clear narrative moment, and safe margins."""

COMPOSITIONS = (
    "Wide environmental view: people are small enough for the workplace, weather, and landscape to tell half the story.",
    "High oblique view over the work surface: hands, tools, and the central object create a strong diagonal through the frame.",
    "Low viewpoint near the central object: let its scale dominate while the characters react beyond it.",
    "Side-on action view with visible movement across the frame; avoid characters merely posing toward the viewer.",
    "Quiet long shot framed through a doorway, boat ribs, pillars, or foliage; use negative space deliberately.",
    "Intimate waist-up scene focused on a consequential hand action; crop background figures and avoid a symmetrical lineup.",
    "Asymmetrical triangular grouping seen from behind one character's shoulder, with the key object clearly between people.",
    "Ground-level or water-level view with foreground tools or materials leading the eye toward the human action.",
)

STORY_LOOKS = (
    "indigo and muted brick-red accents; compact rounded shapes",
    "leaf-green and turmeric-yellow accents; tall narrow silhouettes",
    "deep maroon and copper accents; angular graphic shapes",
    "sea-blue and coral accents; airy curved silhouettes",
    "charcoal and saffron accents; bold blocky silhouettes",
    "violet and madder-red accents; soft looping shapes",
    "teal and clay-orange accents; energetic diagonal shapes",
    "palm-green and river-blue accents; calm horizontal shapes",
    "rust-red and slate-blue accents; tactile workshop shapes",
    "mustard and plum accents; compact bustling-market shapes",
)


def compact(text: str, limit: int) -> str:
    value = " ".join(text.split())
    if len(value) <= limit:
        return value
    return value[: limit - 1].rsplit(" ", 1)[0] + "…"


def main() -> int:
    index = yaml.safe_load((STORY_DIR / "INDEX.yaml").read_text(encoding="utf-8"))
    entries: list[dict[str, object]] = []

    for story_number, contract in enumerate(index["stories"], start=1):
        raw = json.loads(
            (STORY_DIR / contract["file"]).read_text(encoding="utf-8")
        )
        story_pages = {int(page["number"]): page for page in raw["pages"]}
        contract_pages = {
            int(page["number"]): page for page in contract["pages"]
        }
        if tuple(sorted(story_pages)) != tuple(range(1, 7)):
            raise ValueError(f"{contract['file']} must contain pages 1-6")

        for page_number in TARGET_PAGES:
            page = story_pages[page_number]
            page_contract = contract_pages[page_number]
            beat = compact(str(page_contract["beat"]), 520)
            anchors = "; ".join(str(item) for item in contract["period_anchors"])
            required = ", ".join(
                str(item) for item in page_contract.get("must_include", [])
            )
            excerpt = compact(str(page["content"]), 1000)
            page_slot = TARGET_PAGES.index(page_number)
            composition = COMPOSITIONS[
                ((story_number - 1) * len(TARGET_PAGES) + page_slot)
                % len(COMPOSITIONS)
            ]
            story_look = STORY_LOOKS[(story_number - 1) % len(STORY_LOOKS)]
            prompt = (
                f"{STYLE}\n\n"
                f"Story: {contract['title']}. Protagonist: {contract['protagonist']}, "
                "a South Indian teenager; keep this protagonist's appearance and simple "
                "period clothing consistent across all three images for this story. "
                f"Give this story its own visual identity: {story_look}. Do not default "
                "every character to cream-white clothing, identical wide-eyed faces, or "
                "the same hair silhouette used in unrelated stories. Derive age and gender "
                "presentation from the story context. "
                f"Setting: {contract['setting']}. Story context: {compact(contract['summary'], 500)} "
                f"Illustrate page {page_number}: {beat}. Required visible anchors: {required}. "
                f"Historical anchors: {anchors}. Page excerpt for action accuracy: {excerpt} "
                f"Composition assignment: {composition} Show one clear narrative moment, "
                "not a montage. Do not fall back to a centered foreground child with a "
                "supervising adult standing at one side unless the assigned action demands it."
            )
            entries.append(
                {
                    "story_number": story_number,
                    "source_file": contract["file"],
                    "story_id": raw["id"],
                    "title": raw["title"],
                    "page_number": page_number,
                    "file": str(
                        OUTPUT_DIR
                        / raw["id"]
                        / f"page-{page_number}.png"
                    ),
                    "prompt": prompt,
                    "alt_text": compact(
                        f"Storybook illustration from {raw['title']}: {beat}", 300
                    ),
                    "description": compact(beat, 500),
                }
            )

    if len(entries) != 60:
        raise ValueError(f"Expected 60 image entries, found {len(entries)}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = OUTPUT_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(entries, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(entries)} prompts to {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
