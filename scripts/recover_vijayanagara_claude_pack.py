"""Recover the unpublished Vijayanagara Claude pack from local session history.

The original scratchpad was temporary and has been removed, but Claude Code retained
complete file-read results in its project transcript. This script extracts the latest
valid copy of stories 11-20 without changing their content.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SESSION_ID = "b0e31172-a729-4752-bfcd-265f528dc5f4"
CLAUDE_PROJECT = (
    Path.home()
    / ".claude"
    / "projects"
    / "-Users-gowthamram-PycharmProjects-story"
)
SESSION_TRANSCRIPT = CLAUDE_PROJECT / f"{SESSION_ID}.jsonl"
SUBAGENT_TRANSCRIPTS = CLAUDE_PROJECT / SESSION_ID / "subagents"
OUTPUT_DIR = PROJECT_ROOT / "data" / "agent_stories" / "vijayanagara-recovered"
STORY_PATH_RE = re.compile(r"story_(1[1-9]|20)\.json$")
DURABLE_BACKUP_DIR = Path.home() / ".vijayanagara_backup"


def _candidate(
    path: Any,
    content: Any,
    timestamp: str,
    source: Path,
) -> tuple[int, str, dict[str, Any], str, str] | None:
    if not isinstance(path, str) or not isinstance(content, str):
        return None
    match = STORY_PATH_RE.search(path)
    if not match:
        return None
    try:
        payload = json.loads(content)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict) or not isinstance(payload.get("pages"), list):
        return None
    return int(match.group(1)), timestamp, payload, content, source.name


def _extract_candidates() -> dict[int, list[tuple[str, dict[str, Any], str, str]]]:
    transcripts = [SESSION_TRANSCRIPT, *sorted(SUBAGENT_TRANSCRIPTS.glob("*.jsonl"))]
    candidates: dict[int, list[tuple[str, dict[str, Any], str, str]]] = {
        number: [] for number in range(11, 21)
    }

    for transcript in transcripts:
        if not transcript.exists():
            continue
        with transcript.open(encoding="utf-8", errors="replace") as handle:
            for line in handle:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                timestamp = str(event.get("timestamp", ""))
                result = event.get("toolUseResult")
                if not isinstance(result, dict):
                    continue

                possible_results = [result]
                file_result = result.get("file")
                if isinstance(file_result, dict):
                    possible_results.append(file_result)

                for item in possible_results:
                    found = _candidate(
                        item.get("filePath") or item.get("file_path"),
                        item.get("content"),
                        timestamp,
                        transcript,
                    )
                    if found is None:
                        continue
                    number, found_at, payload, raw, source = found
                    candidates[number].append((found_at, payload, raw, source))

    return candidates


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def main() -> None:
    candidates = _extract_candidates()
    missing = [number for number, values in candidates.items() if not values]
    if missing:
        raise SystemExit(f"Missing complete transcript copies for stories: {missing}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {
        "empire_id": "vijayanagara-empire",
        "recovery_source": "Claude Code local session history",
        "source_session_id": SESSION_ID,
        "recovery_state": "complete prose; publication review metadata remains in source history",
        "published": False,
        "stories": [],
    }

    for number in range(11, 21):
        timestamp, payload, raw, source = max(candidates[number], key=lambda item: item[0])
        title = str(payload.get("title") or f"Story {number}")
        filename = f"{number:02d}_{_slug(title)}.json"
        output_path = OUTPUT_DIR / filename

        durable_backup = DURABLE_BACKUP_DIR / f"story_{number:02d}.json"
        source_kind = "claude_transcript_full_file_read"
        if durable_backup.exists():
            backup_raw = durable_backup.read_text(encoding="utf-8")
            if json.loads(backup_raw) != payload:
                raise SystemExit(
                    f"Durable backup differs from transcript for story {number}"
                )
            raw = backup_raw
            source_kind = "claude_durable_backup"

        # Preserve the original serialized story bytes except for a final newline.
        output_path.write_text(raw.rstrip("\n") + "\n", encoding="utf-8")
        digest = hashlib.sha256(output_path.read_bytes()).hexdigest()
        manifest["stories"].append(
            {
                "number": number,
                "title": title,
                "file": filename,
                "pages": len(payload["pages"]),
                "source_timestamp": timestamp,
                "source_transcript": source,
                "source_kind": source_kind,
                "sha256": digest,
            }
        )

    manifest_path = OUTPUT_DIR / "RECOVERY_MANIFEST.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Recovered 10 stories to {OUTPUT_DIR}")
    for story in manifest["stories"]:
        print(f"  {story['number']}: {story['title']} ({story['pages']} pages)")


if __name__ == "__main__":
    main()
