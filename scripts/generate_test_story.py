"""Generate a test story for the Chola Empire and inspect quality."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.pipeline.generator import StoryGenerator


async def main() -> None:
    print("=" * 70)
    print("GENERATING TEST STORY: Chola Empire")
    print("=" * 70)

    generator = StoryGenerator()
    state = await generator.generate(
        empire_id="chola-empire",
        target_age=14,
        genre_tags=["historical fiction", "maritime adventure"],
    )

    print(f"\nStatus: {state['generation_status']}")
    print(f"Story ID: {state['story_id']}")
    print(f"Title: {state['title']}")
    print(f"Subtitle: {state['subtitle']}")
    print(f"QA Score: {state['qa_score']}")
    print(f"QA Passed: {state['qa_passed']}")
    print(f"Pages: {len(state['pages'])}")
    if state.get("error"):
        print(f"Error: {state['error']}")

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(state["summary"])

    print("\n" + "=" * 70)
    print("FULL STORY")
    print("=" * 70)
    for page in state["pages"]:
        print(f"\n--- Page {page.number} ({page.word_count} words) ---")
        print(page.content)

    print("\n" + "=" * 70)
    print("QA REPORT")
    print("=" * 70)
    if state["qa_reports"]:
        for report in state["qa_reports"]:
            print(json.dumps(report, indent=2))
    else:
        print("No QA report generated.")

    print("\n" + "=" * 70)
    print("IMAGE PROMPTS")
    print("=" * 70)
    for i, prompt in enumerate(state.get("image_prompts", [])):
        print(f"\nPage {i + 1}: {prompt[:200]}...")

    print("\n" + "=" * 70)
    print("QUALITY INSPECTION")
    print("=" * 70)
    _inspect_quality(state)


def _inspect_quality(state: dict) -> None:
    """Inspect the generated story for common issues."""
    pages = state.get("pages", [])
    if not pages:
        print("No pages to inspect.")
        return

    all_text = " ".join(p.content for p in pages).lower()

    banned_words = [
        "tapestry", "delve", "embark", "journey unfolds", "in the heart of",
        "nestled", "bustling", "vibrant", "testament", "beacons", "resilience",
        "luminous", "realm", "poignant", "symphony", "cascade", "moreover",
        "furthermore", "in conclusion", "it's important to note", "as we journey",
        "undoubtedly", "whimsical", "metropolis", "ever-changing", "remember that",
        "let's explore", "rich tapestry", "woven tapestry", "diving into",
        "at the heart of", "beacon of", "resilient spirit", "mystical realm",
    ]

    found = []
    for word in banned_words:
        if word in all_text:
            count = all_text.count(word)
            found.append((word, count))

    if found:
        print(f"\nBANNED WORDS FOUND ({len(found)} unique):")
        for word, count in sorted(found, key=lambda x: -x[1]):
            print(f"  - '{word}': {count} occurrence(s)")
    else:
        print("\nNo banned words found. Good!")

    # Word count analysis
    word_counts = [p.word_count for p in pages]
    avg_wc = sum(word_counts) / len(word_counts) if word_counts else 0
    print(f"\nWORD COUNT ANALYSIS:")
    print(f"  Average: {avg_wc:.1f} words/page")
    print(f"  Range: {min(word_counts) if word_counts else 0} - {max(word_counts) if word_counts else 0}")
    short_pages = [i + 1 for i, wc in enumerate(word_counts) if wc < 150]
    long_pages = [i + 1 for i, wc in enumerate(word_counts) if wc > 250]
    if short_pages:
        print(f"  WARNING: Pages too short (<150 words): {short_pages}")
    if long_pages:
        print(f"  WARNING: Pages too long (>250 words): {long_pages}")

    # Check for repetition
    first_words = [p.content.split()[0].lower() if p.content.split() else "" for p in pages]
    repeats = {}
    for i, fw in enumerate(first_words):
        if fw in repeats:
            repeats[fw].append(i + 1)
        else:
            repeats[fw] = [i + 1]
    repeated = {k: v for k, v in repeats.items() if len(v) > 2}
    if repeated:
        print(f"\nREPETITIVE OPENING WORDS:")
        for word, pages_list in repeated.items():
            print(f"  '{word}' starts pages: {pages_list}")
    else:
        print("\nNo repetitive opening words. Good!")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
