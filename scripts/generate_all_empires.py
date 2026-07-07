"""Generate all stories for all empires.

Usage (from project root):
    .venv/bin/python scripts/generate_all_empires.py --count-per-empire 20

Output:
    Saves each story JSON to scripts/output/YYYY-MM-DD/<empire>/<story_id>.json
    Saves a master manifest to scripts/output/YYYY-MM-DD/master_manifest.json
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate all stories for all empires.")
    parser.add_argument("--count-per-empire", type=int, default=20, help="Stories per empire")
    parser.add_argument("--target-age", type=int, default=14, help="Target reader age")
    parser.add_argument("--page-count", type=int, default=None, help="Preferred page count")
    parser.add_argument("--output-dir", type=str, default="scripts/output", help="Output directory")
    parser.add_argument("--empires", type=str, default="", help="Comma-separated empire slugs (default: all from Firestore)")
    parser.add_argument("--resume", action="store_true", help="Skip empires already at target count")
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

    # Determine empires to process
    if args.empires:
        empire_ids = [e.strip() for e in args.empires.split(",") if e.strip()]
    else:
        print("Fetching empires from Firestore...")
        try:
            empires, _ = await firestore.list_empires(limit=100)
            empire_ids = [e.id for e in empires]
        except Exception as e:
            print(f"Failed to list empires: {e}")
            return 1

    print(f"\n{'='*70}")
    print(f"GENERATING STORIES FOR {len(empire_ids)} EMPIRES")
    print(f"Target: {args.count_per_empire} stories each = {len(empire_ids) * args.count_per_empire} total")
    print(f"{'='*70}")

    master_manifest: dict[str, list[dict]] = {}
    total_success = 0
    total_fail = 0

    for empire_id in empire_ids:
        print(f"\n{'='*70}")
        print(f"EMPIRE: {empire_id}")
        print(f"{'='*70}")

        # Resume check
        existing_count = 0
        if args.resume:
            try:
                empire = await firestore.get_empire(empire_id)
                if empire:
                    existing_count = getattr(empire, "published_story_count", 0)
                    if existing_count >= args.count_per_empire:
                        print(f"  Resume: {existing_count} already done. Skipping.")
                        master_manifest[empire_id] = [{"status": "skipped", "reason": "already complete"}]
                        continue
            except Exception:
                pass

        empire_manifest: list[dict] = []
        avoid_story_briefs: list[str] = []
        empire_success = 0
        empire_fail = 0

        for index in range(args.count_per_empire):
            print(f"  Story {index + 1}/{args.count_per_empire}...", end=" ", flush=True)
            try:
                state = await generator.generate(
                    empire_id=empire_id,
                    target_age=args.target_age,
                    genre_tags=["historical fiction", "adventure"],
                    target_page_count=args.page_count,
                    avoid_story_briefs=avoid_story_briefs,
                )

                output_path = _save_result(state, output_dir, empire_id)
                entry = {
                    "index": index + 1,
                    "story_id": state.get("story_id"),
                    "title": state.get("title"),
                    "status": state.get("generation_status"),
                    "qa_score": state.get("qa_score"),
                    "qa_passed": state.get("qa_passed"),
                    "error": state.get("error"),
                }
                empire_manifest.append(entry)

                if state.get("title") and state.get("summary"):
                    brief = f"{state.get('title')} -- {state.get('subtitle', '')}. {state.get('summary')}"
                    avoid_story_briefs.append(brief)

                if state.get("generation_status") == "published":
                    empire_success += 1
                    total_success += 1
                    print(f"OK  QA={state.get('qa_score', 0):.3f}")
                else:
                    empire_fail += 1
                    total_fail += 1
                    print(f"FAIL  {state.get('error', 'unknown')}")

            except Exception as e:
                empire_fail += 1
                total_fail += 1
                print(f"FAIL  {e}")
                traceback.print_exc()

        master_manifest[empire_id] = empire_manifest
        print(f"  Empire result: {empire_success} OK, {empire_fail} FAIL")

    # Save master manifest
    master_path = output_dir / today / "master_manifest.json"
    master_path.parent.mkdir(parents=True, exist_ok=True)
    with open(master_path, "w", encoding="utf-8") as f:
        json.dump({
            "generated_at": datetime.now(UTC).isoformat(),
            "empires": empire_ids,
            "count_per_empire": args.count_per_empire,
            "total_success": total_success,
            "total_failed": total_fail,
            "results": master_manifest,
        }, f, indent=2, default=str, ensure_ascii=False)

    print(f"\n{'='*70}")
    print(f"MASTER DONE")
    print(f"Total success: {total_success}  |  Total failed: {total_fail}")
    print(f"Master manifest: {master_path}")
    print(f"{'='*70}")
    return 1 if total_fail > 0 else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
