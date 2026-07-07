"""Generate a single story for one empire.

Usage (from project root):
    .venv/bin/python scripts/generate_single_story.py --empire chola-empire

Output:
    Saves JSON result to scripts/output/YYYY-MM-DD/<empire>/<story_id>.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.pipeline.generator import StoryGenerator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate one story for an empire.")
    parser.add_argument("--empire", required=True, help="Empire slug, e.g. chola-empire")
    parser.add_argument("--target-age", type=int, default=14, help="Target reader age")
    parser.add_argument("--page-count", type=int, default=None, help="Preferred page count")
    parser.add_argument("--output-dir", type=str, default="scripts/output", help="Output directory")
    return parser.parse_args()


def _save_result(result: dict, output_dir: Path, empire_id: str) -> Path:
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    empire_dir = output_dir / today / empire_id
    empire_dir.mkdir(parents=True, exist_ok=True)

    story_id = result.get("story_id", "unknown")
    file_path = empire_dir / f"{story_id}.json"

    serializable = {}
    for k, v in result.items():
        if k == "empire" and v is not None:
            serializable[k] = v.model_dump()
        elif k == "pages":
            serializable[k] = [p.model_dump() for p in v]
        elif k in ("historical_report", "tone_report", "coherence_report", "continuity_report", "image_qa_report", "content_report"):
            serializable[k] = v
        elif isinstance(v, (str, int, float, bool, list, dict, type(None))):
            serializable[k] = v
        else:
            serializable[k] = str(v)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2, default=str, ensure_ascii=False)

    return file_path


async def main() -> int:
    args = parse_args()
    generator = StoryGenerator()

    print(f"\n{'='*70}")
    print(f"GENERATING 1 STORY: {args.empire}")
    print(f"{'='*70}")

    state = await generator.generate(
        empire_id=args.empire,
        target_age=args.target_age,
        genre_tags=["historical fiction", "adventure"],
        target_page_count=args.page_count,
    )

    output_path = _save_result(state, Path(args.output_dir), args.empire)

    # Print summary
    print(f"\nTitle:        {state.get('title')}")
    print(f"Subtitle:     {state.get('subtitle')}")
    print(f"Status:       {state.get('generation_status')}")
    print(f"Story ID:     {state.get('story_id')}")
    print(f"Pages:        {len(state.get('pages', []))}")
    print(f"QA Score:     {state.get('qa_score'):.4f}")
    print(f"QA Passed:    {state.get('qa_passed')}")
    print(f"Revisions:    {state.get('revision_count', 0)}")

    print(f"\n--- QA Breakdown ---")
    for r in state.get("qa_reports", []):
        name = r.get("agent_name", "Unknown")
        score = r.get("score", 0.0)
        passed = "PASS" if r.get("passed") else "FAIL"
        print(f"  {name:20s} {score:.3f}  [{passed}]")

    print(f"\nImages:       {len([u for u in state.get('image_urls', []) if u])} generated")
    print(f"Saved to:      {output_path}")

    if state.get("error"):
        print(f"\nERROR: {state['error']}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
