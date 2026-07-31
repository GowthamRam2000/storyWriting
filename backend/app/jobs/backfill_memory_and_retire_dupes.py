"""Cloud Run Job entrypoint for backfilling story-memory embeddings and
retiring near-duplicate stories.

53 stories published before the memory-embedding layer existed have
``storyMemories`` rows missing ``embedding``/``fingerprint`` (or, in a few
cases, no memory row at all). This job is idempotent and safe to re-run:

1. Backfill every live story's memory row with a fingerprint + embedding,
   reconstructing a minimal row (no LLM calls) when one is missing entirely.
2. Cluster near-duplicate stories via exact-title matches and cosine
   similarity, within and across empires.
3. Write a JSON report of what was found and, only when ``JOB_APPLY=1``,
   retire (``generation_status="retired"``) every duplicate but the best
   of each cluster.
"""

from __future__ import annotations

import asyncio
import itertools
import json
import os
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import structlog

from app.config import Settings, get_settings
from app.models.story import Story
from app.pipeline.story_quality import fingerprint_for
from app.services.firestore import LIVE_STORY_STATUSES, FirestoreService
from app.services.gemini_client import GeminiClient
from app.services.similarity import cosine_similarity

logger = structlog.get_logger()

# Operational limits kept as constants rather than env vars: the job spec
# only calls for the five JOB_DEDUP_*/JOB_APPLY/JOB_REPORT_PATH knobs below.
_EMPIRE_LIST_LIMIT = 200
_STORY_LIST_LIMIT_PER_EMPIRE = 500
_MEMORY_SCAN_LIMIT = 2000
_EMBED_BATCH_SIZE = 32


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return int(raw)


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return float(raw)


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name, "").strip().lower()
    if not raw:
        return default
    return raw in {"1", "true", "yes", "y", "on"}


def _env_str(name: str, default: str) -> str:
    raw = os.getenv(name, "").strip()
    return raw or default


class UnionFind:
    """Minimal union-find over a fixed set of string ids."""

    def __init__(self, ids: list[str]) -> None:
        self._parent = {item: item for item in ids}

    def find(self, item: str) -> str:
        root = item
        while self._parent[root] != root:
            root = self._parent[root]
        while self._parent[item] != root:
            self._parent[item], item = root, self._parent[item]
        return root

    def union(self, a: str, b: str) -> None:
        root_a, root_b = self.find(a), self.find(b)
        if root_a != root_b:
            self._parent[root_a] = root_b


@dataclass
class MemoryRow:
    story_id: str
    empire_id: str
    title: str
    qa_score: float
    created_at: Any
    embedding: list[float] = field(default_factory=list)
    fingerprint: str = ""


@dataclass
class Edge:
    a: str
    b: str
    reason: str


@dataclass
class BackfillResult:
    rows: list[MemoryRow]
    total_live_stories: int
    backfilled_embeddings: int
    backfilled_fingerprints: int
    reconstructed_memories: int


def _normalized_title(title: str) -> str:
    return (title or "").strip().casefold()


def _fingerprint_for_memory(memory: dict[str, Any]) -> str:
    """Mirror the key-fallback logic in ``nodes._generate_story_memory``."""
    story_engine = memory.get("story_engine")
    engine = story_engine if isinstance(story_engine, dict) else {}
    return fingerprint_for(
        role=str(memory.get("protagonist_role", "")),
        conflict_engine=str(
            engine.get("conflict_engine") or memory.get("conflict_type", "")
        ),
        resolution_mode=str(engine.get("resolution_mode", "")),
    )


def _reconstruct_memory(story: Story) -> dict[str, Any]:
    """Build a minimal deterministic memory row straight from the Story doc.

    No LLM calls here by design -- this job stays cheap and deterministic.
    """
    return {
        "title": story.title,
        "subtitle": story.subtitle or "",
        "plot_summary": story.summary or "",
        "empire_id": story.empire_id,
        "page_count": story.page_count,
        "qa_score": story.qa_score,
        "generation_status": story.generation_status,
        "protagonist_role": "",
        "protagonist_age": None,
        "main_setting": "",
        "central_object": "",
        "conflict_type": "",
        "antagonist_type": "",
        "relationship_core": "",
        "emotional_arc": "",
        "climax_mechanism": "",
        "story_engine": {},
        "social_world": "",
        "conflict_engine": "",
        "resolution_mode": "",
        "authority_mode": "",
        "similarity_risk": "",
        "historical_motifs": [],
        "keywords": [],
        "created_at": story.created_at,
    }


async def _embed_missing(
    gemini: GeminiClient,
    pending: list[tuple[str, str]],
    batch_size: int,
) -> dict[str, list[float]]:
    """Batch-embed (story_id, text) pairs; skips a batch on failure rather
    than failing the whole run."""
    result: dict[str, list[float]] = {}
    for start in range(0, len(pending), batch_size):
        batch = pending[start : start + batch_size]
        try:
            vectors = await gemini.embed([text for _, text in batch])
        except Exception as e:
            logger.warning(
                "dedup.embed_batch_failed",
                batch_start=start,
                batch_size=len(batch),
                error=str(e)[:300],
            )
            continue
        for index, (story_id, _text) in enumerate(batch):
            if index < len(vectors) and vectors[index]:
                result[story_id] = vectors[index]
    return result


async def _backfill_memories(
    firestore: FirestoreService,
    gemini: GeminiClient,
) -> BackfillResult:
    empires, _ = await firestore.list_empires(limit=_EMPIRE_LIST_LIMIT)
    all_memories = await firestore.list_story_memories(limit=_MEMORY_SCAN_LIMIT)
    memory_by_story_id: dict[str, dict[str, Any]] = {}
    for row in all_memories:
        story_id = str(row.get("story_id") or row.get("id") or "")
        if story_id:
            memory_by_story_id[story_id] = row

    memory_cache: dict[str, dict[str, Any]] = {}
    changed_story_ids: set[str] = set()
    total_live = 0
    reconstructed = 0
    backfilled_fingerprints = 0
    pending_embeds: list[tuple[str, str]] = []

    for empire in empires:
        stories, _ = await firestore.list_stories_by_empire(
            empire.id, limit=_STORY_LIST_LIMIT_PER_EMPIRE
        )
        for story in stories:
            if story.generation_status not in LIVE_STORY_STATUSES:
                continue
            total_live += 1

            existing = memory_by_story_id.get(story.id)
            if existing is None:
                memory = _reconstruct_memory(story)
                reconstructed += 1
                changed_story_ids.add(story.id)
            else:
                memory = dict(existing)
                memory.pop("id", None)

            # Defend clustering correctness even if a stale row's empire_id drifted.
            memory["empire_id"] = story.empire_id
            memory.setdefault("title", story.title)

            if not memory.get("fingerprint"):
                memory["fingerprint"] = _fingerprint_for_memory(memory)
                backfilled_fingerprints += 1
                changed_story_ids.add(story.id)

            memory_cache[story.id] = memory
            if not memory.get("embedding"):
                text = f"{memory.get('title', '')}\n{memory.get('plot_summary', '')}"
                pending_embeds.append((story.id, text))

    embed_map = await _embed_missing(gemini, pending_embeds, _EMBED_BATCH_SIZE)
    for story_id, vector in embed_map.items():
        memory_cache[story_id]["embedding"] = vector
        changed_story_ids.add(story_id)

    for story_id in changed_story_ids:
        await firestore.create_story_memory(story_id, memory_cache[story_id])

    rows = [
        MemoryRow(
            story_id=story_id,
            empire_id=str(memory.get("empire_id", "")),
            title=str(memory.get("title", "")),
            qa_score=float(memory.get("qa_score", 0.0) or 0.0),
            created_at=memory.get("created_at"),
            embedding=list(memory.get("embedding") or []),
            fingerprint=str(memory.get("fingerprint", "")),
        )
        for story_id, memory in memory_cache.items()
        if memory.get("embedding")
    ]

    logger.info(
        "dedup.backfill_done",
        empires=len(empires),
        total_live_stories=total_live,
        reconstructed_memories=reconstructed,
        backfilled_fingerprints=backfilled_fingerprints,
        backfilled_embeddings=len(embed_map),
        persisted=len(changed_story_ids),
        rows_with_embeddings=len(rows),
    )

    return BackfillResult(
        rows=rows,
        total_live_stories=total_live,
        backfilled_embeddings=len(embed_map),
        backfilled_fingerprints=backfilled_fingerprints,
        reconstructed_memories=reconstructed,
    )


def _created_at_sort_value(value: Any) -> float:
    """Earliest-first sort key; unknown created_at sorts last."""
    if value is not None and hasattr(value, "timestamp"):
        try:
            return float(value.timestamp())
        except Exception:
            pass
    return float("inf")


def _row_summary(row: MemoryRow) -> dict[str, Any]:
    return {
        "story_id": row.story_id,
        "empire_id": row.empire_id,
        "title": row.title,
        "qa_score": row.qa_score,
    }


def _cluster_rows(
    rows: list[MemoryRow],
    *,
    within_threshold: float,
    cross_threshold: float,
    scope: str,
) -> list[dict[str, Any]]:
    if len(rows) < 2:
        return []

    uf = UnionFind([row.story_id for row in rows])
    edges: list[Edge] = []

    by_title: dict[str, list[MemoryRow]] = defaultdict(list)
    for row in rows:
        norm = _normalized_title(row.title)
        if norm:
            by_title[norm].append(row)
    for group in by_title.values():
        if len(group) < 2:
            continue
        base = group[0]
        for other in group[1:]:
            uf.union(base.story_id, other.story_id)
            edges.append(Edge(base.story_id, other.story_id, "exact_title"))

    for a, b in itertools.combinations(rows, 2):
        same_empire = a.empire_id == b.empire_id
        score = cosine_similarity(a.embedding, b.embedding)
        if same_empire and score >= within_threshold:
            uf.union(a.story_id, b.story_id)
            edges.append(Edge(a.story_id, b.story_id, "within_empire_similarity"))
        elif not same_empire and scope == "global" and score >= cross_threshold:
            uf.union(a.story_id, b.story_id)
            edges.append(Edge(a.story_id, b.story_id, "cross_empire_similarity"))

    groups: dict[str, list[MemoryRow]] = defaultdict(list)
    for row in rows:
        groups[uf.find(row.story_id)].append(row)

    clusters: list[dict[str, Any]] = []
    for members in groups.values():
        if len(members) < 2:
            continue
        ordered = sorted(
            members,
            key=lambda r: (
                -r.qa_score,
                _created_at_sort_value(r.created_at),
                r.story_id,
            ),
        )
        winner, *losers = ordered

        member_ids = {m.story_id for m in members}
        cluster_edges = [e for e in edges if e.a in member_ids and e.b in member_ids]
        max_similarity = max(
            (
                cosine_similarity(a.embedding, b.embedding)
                for a, b in itertools.combinations(members, 2)
            ),
            default=0.0,
        )

        clusters.append(
            {
                "kept": _row_summary(winner),
                "retired": [_row_summary(r) for r in losers],
                "max_similarity": max_similarity,
                "edge_reasons": sorted({e.reason for e in cluster_edges}),
            }
        )

    clusters.sort(key=lambda c: c["kept"]["story_id"])
    return clusters


def _build_report(
    *,
    scope: str,
    within_threshold: float,
    cross_threshold: float,
    backfill: BackfillResult,
    clusters: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "scope": scope,
        "thresholds": {
            "within_empire": within_threshold,
            "cross_empire": cross_threshold,
        },
        "total_live_stories": backfill.total_live_stories,
        "backfilled_embeddings": backfill.backfilled_embeddings,
        "backfilled_fingerprints": backfill.backfilled_fingerprints,
        "reconstructed_memories": backfill.reconstructed_memories,
        "clusters": clusters,
        "total_retired": sum(len(c["retired"]) for c in clusters),
    }


async def main() -> int:
    settings: Settings = get_settings()

    apply_retirements = _env_bool("JOB_APPLY", False)
    # Defaults calibrated against gemini-embedding-001 on the live corpus
    # (all-pairs median ≈0.88; true duplicates >=0.93) — lower values chain
    # the whole library into one union-find cluster.
    within_threshold = _env_float("JOB_DEDUP_RETIRE_THRESHOLD", 0.93)
    cross_threshold = _env_float("JOB_DEDUP_CROSS_EMPIRE_THRESHOLD", 0.935)
    scope = _env_str("JOB_DEDUP_SCOPE", "global").strip().lower()
    if scope not in {"global", "within_empire"}:
        logger.warning("dedup.invalid_scope", scope=scope, using="global")
        scope = "global"
    report_path = Path(_env_str("JOB_REPORT_PATH", "backfill_dedup_report.json"))

    firestore = FirestoreService(settings)
    gemini = GeminiClient(settings)

    logger.info(
        "dedup.start",
        scope=scope,
        within_threshold=within_threshold,
        cross_threshold=cross_threshold,
        apply=apply_retirements,
    )

    backfill = await _backfill_memories(firestore, gemini)
    clusters = _cluster_rows(
        backfill.rows,
        within_threshold=within_threshold,
        cross_threshold=cross_threshold,
        scope=scope,
    )
    report = _build_report(
        scope=scope,
        within_threshold=within_threshold,
        cross_threshold=cross_threshold,
        backfill=backfill,
        clusters=clusters,
    )

    if apply_retirements:
        for cluster in clusters:
            kept = cluster["kept"]
            for retired in cluster["retired"]:
                await firestore.update_story(
                    retired["story_id"], {"generation_status": "retired"}
                )
                logger.info(
                    "dedup.retired",
                    story_id=retired["story_id"],
                    title=retired["title"],
                    empire_id=retired["empire_id"],
                    kept_story_id=kept["story_id"],
                    kept_title=kept["title"],
                )

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    logger.info(
        "dedup.done",
        scope=scope,
        total_live_stories=report["total_live_stories"],
        backfilled_embeddings=report["backfilled_embeddings"],
        backfilled_fingerprints=report["backfilled_fingerprints"],
        reconstructed_memories=report["reconstructed_memories"],
        clusters=len(clusters),
        total_retired=report["total_retired"],
        applied=apply_retirements,
        report_path=str(report_path),
    )
    return 0


if __name__ == "__main__":
    asyncio.run(main())
