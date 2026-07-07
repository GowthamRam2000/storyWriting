"""Generate all stories for a single empire (default 20).

Usage (from project root):
    .venv/bin/python scripts/generate_empire_stories.py --empire chola-empire --count 20

Output:
    Saves each story JSON to scripts/output/YYYY-MM-DD/<empire>/<story_id>.json
    Saves a manifest to scripts/output/YYYY-MM-DD/<empire>/manifest.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import traceback
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.pipeline.generator import StoryGenerator
from app.services.firestore import FirestoreService
from app.config import get_settings


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate all stories for one empire.")
    parser.add_argument("--empire", required=True, help="Empire slug, e.g. chola-empire")
    parser.add_argument("--count", type=int, default=20, help="Number of stories to generate")
    parser.add_argument("--target-age", type=int, default=14, help="Target reader age")
    parser.add_argument("--page-count", type=int, default=None, help="Preferred page count")
    parser.add_argument("--output-dir", type=str, default="scripts/output", help="Output directory")
    parser.add_argument("--resume", action="store_true", help="Skip if story count in Firestore already >= count")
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
    firestore = FirestoreService()
    output_dir = Path(args.output_dir)
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    empire_dir = output_dir / today / args.empire
    empire_dir.mkdir(parents=True, exist_ok=True)

    # Resume check
    existing_count = 0
    if args.resume:
        try:
            empire = await firestore.get_empire(args.empire)
            if empire:
                existing_count = getattr(empire, "published_story_count", 0)
                print(f"Empire has {existing_count} existing stories in Firestore.")
                if existing_count >= args.count:
                    print("Resume: target count already reached. Nothing to do.")
                    return 0
        except Exception as e:
            print(f"Resume check failed (proceeding anyway): {e}")

    print(f"\n{'='*70}")
    print(f"GENERATING {args.count} STORIES FOR: {args.empire}")
    print(f"{'='*70}")

    manifest: list[dict] = []
    avoid_story_briefs: list[str] = []
    success = 0
    fail = 0

    start_index = existing_count if args.resume else 0

    for index in range(start_index, args.count):
        print(f"\n--- Story {index + 1}/{args.count} ---")
        try:
            state = await generator.generate(
                empire_id=args.empire,
                target_age=args.target_age,
                genre_tags=["historical fiction", "adventure"],
                target_page_count=args.page_count,
                avoid_story_briefs=avoid_story_briefs,
            )

            output_path = _save_result(state, output_dir, args.empire)
            manifest.append({
                "index": index + 1,
                "story_id": state.get("story_id"),
                "title": state.get("title"),
                "status": state.get("generation_status"),
                "qa_score": state.get("qa_score"),
                "qa_passed": state.get("qa_passed"),
                "revision_count": state.get("revision_count", 0),
                "error": state.get("error"),
                "saved_to": str(output_path),
            })

            if state.get("title") and state.get("summary"):
                brief = f"{state.get('title')} -- {state.get('subtitle', '')}. {state.get('summary')}"
                avoid_story_briefs.append(brief)

            if state.get("generation_status") == "published":
                success += 1
                print(f"  OK  | {state.get('title')} | QA={state.get('qa_score'):.3f}")
            else:
                fail += 1
                print(f"  FAIL | {state.get('title')} | {state.get('error', 'unknown error')}")

        except Exception as e:
            fail += 1
            print(f"  FAIL | Exception: {e}")
            traceback.print_exc()

    # Save manifest
    manifest_path = empire_dir / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({
            "empire": args.empire,
            "generated_at": datetime.now(UTC).isoformat(),
            "target_count": args.count,
            "success": success,
            "failed": fail,
            "stories": manifest,
        }, f, indent=2, default=str, ensure_ascii=False)

    print(f"\n{'='*70}")
    print(f"DONE: {success} success, {fail} failed")
    print(f"Manifest: {manifest_path}")
    print(f"{'='*70}")
    return 1 if fail > 0 else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
