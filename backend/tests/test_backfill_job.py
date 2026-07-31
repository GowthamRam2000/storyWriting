"""Tests for the memory-backfill + near-duplicate-retirement job."""

from __future__ import annotations

import json
import math
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from app.jobs import backfill_memory_and_retire_dupes as job
from app.models.empire import Empire
from app.models.story import Story


def _empire(empire_id: str, name: str) -> Empire:
    return Empire(
        id=empire_id,
        name=name,
        time_period="c. 300 BCE - 1279 CE",
        region="South India",
        overview="A test empire.",
    )


def _story(
    story_id: str,
    empire_id: str,
    title: str,
    *,
    qa_score: float = 0.8,
    status: str = "published",
    summary: str = "A test summary.",
) -> Story:
    return Story(
        id=story_id,
        empire_id=empire_id,
        title=title,
        subtitle="A subtitle",
        summary=summary,
        qa_score=qa_score,
        generation_status=status,
    )


def _memory_row(
    story_id: str,
    empire_id: str,
    title: str,
    *,
    qa_score: float = 0.8,
    embedding: list[float] | None = None,
    fingerprint: str = "seed-role|seed-conflict|seed-resolution",
    plot_summary: str = "A test summary.",
) -> dict[str, Any]:
    return {
        "story_id": story_id,
        "id": story_id,
        "title": title,
        "subtitle": "A subtitle",
        "plot_summary": plot_summary,
        "empire_id": empire_id,
        "qa_score": qa_score,
        "embedding": embedding if embedding is not None else [],
        "fingerprint": fingerprint,
        "created_at": datetime(2026, 1, 1, tzinfo=UTC),
    }


class FakeFirestore:
    def __init__(
        self,
        empires: list[Empire],
        stories_by_empire: dict[str, list[Story]],
        memories: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        self.empires = empires
        self.stories_by_empire = stories_by_empire
        self.memories: dict[str, dict[str, Any]] = dict(memories or {})
        self.create_story_memory_calls: list[tuple[str, dict[str, Any]]] = []
        self.update_story_calls: list[tuple[str, dict[str, Any]]] = []

    async def list_empires(
        self, limit: int = 100, offset: int = 0
    ) -> tuple[list[Empire], int]:
        return self.empires, len(self.empires)

    async def list_stories_by_empire(
        self,
        empire_id: str,
        limit: int = 50,
        offset: int = 0,
        include_retired: bool = False,
    ) -> tuple[list[Story], int]:
        stories = self.stories_by_empire.get(empire_id, [])
        return stories, len(stories)

    async def list_story_memories(self, limit: int = 100) -> list[dict[str, Any]]:
        return [dict(row) for row in self.memories.values()]

    async def create_story_memory(self, story_id: str, memory: dict[str, Any]) -> None:
        payload = dict(memory)
        self.create_story_memory_calls.append((story_id, payload))
        stored = dict(payload)
        stored["story_id"] = story_id
        stored["id"] = story_id
        self.memories[story_id] = stored

    async def update_story(self, story_id: str, data: dict[str, Any]) -> None:
        self.update_story_calls.append((story_id, dict(data)))


def _fallback_vector(text: str, dim: int = 64) -> list[float]:
    """Deterministic, effectively-orthogonal vector for texts with no explicit mapping."""
    vec = [0.0] * dim
    vec[abs(hash(text)) % dim] = 1.0
    return vec


def make_fake_gemini_client(vectors: dict[str, list[float]]) -> type:
    class _FakeGeminiClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            self.vectors = vectors
            self.calls: list[list[str]] = []

        async def embed(
            self,
            texts: list[str],
            *,
            model: str | None = None,
            task_type: str = "SEMANTIC_SIMILARITY",
        ) -> list[list[float]]:
            self.calls.append(list(texts))
            return [self.vectors.get(text, _fallback_vector(text)) for text in texts]

    return _FakeGeminiClient


def _cluster_member_ids(cluster: dict[str, Any]) -> set[str]:
    return {cluster["kept"]["story_id"]} | {r["story_id"] for r in cluster["retired"]}


# ---------------------------------------------------------------------------
# Test 1 -- backfill fills missing fields and reconstructs missing rows
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_backfill_fills_missing_fields_and_reconstructs_missing_row(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    empire = _empire("chola-empire", "Chola Empire")
    s1 = _story("s1", "chola-empire", "The Bronze Apprentice", qa_score=0.7)
    s2 = _story(
        "s2", "chola-empire", "The River Bell", qa_score=0.6, summary="A river tale."
    )

    existing_row = {
        "story_id": "s1",
        "id": "s1",
        "title": "The Bronze Apprentice",
        "plot_summary": "A test summary.",
        "empire_id": "chola-empire",
        "qa_score": 0.7,
        "protagonist_role": "apprentice",
        "story_engine": {
            "conflict_engine": "false accusation",
            "resolution_mode": "public proof",
        },
        "embedding": [],
        "created_at": datetime(2026, 1, 1, tzinfo=UTC),
        # no "fingerprint" key at all
    }
    fake_fs = FakeFirestore(
        empires=[empire],
        stories_by_empire={"chola-empire": [s1, s2]},
        memories={"s1": existing_row},
    )
    monkeypatch.setattr(job, "FirestoreService", lambda *_a, **_kw: fake_fs)
    monkeypatch.setattr(job, "GeminiClient", make_fake_gemini_client({}))
    report_path = tmp_path / "report1.json"
    monkeypatch.setenv("JOB_REPORT_PATH", str(report_path))
    monkeypatch.delenv("JOB_APPLY", raising=False)

    exit_code = await job.main()

    assert exit_code == 0
    calls = dict(fake_fs.create_story_memory_calls)
    assert set(calls) == {"s1", "s2"}

    s1_payload = calls["s1"]
    assert s1_payload["fingerprint"] == "apprentice|false accusation|public proof"
    assert len(s1_payload["embedding"]) > 0

    s2_payload = calls["s2"]
    assert s2_payload["title"] == "The River Bell"
    assert s2_payload["plot_summary"] == "A river tale."
    assert s2_payload["empire_id"] == "chola-empire"
    assert s2_payload["qa_score"] == 0.6
    assert s2_payload["fingerprint"] == "||"
    assert len(s2_payload["embedding"]) > 0

    report = json.loads(report_path.read_text())
    assert report["total_live_stories"] == 2
    assert report["reconstructed_memories"] == 1
    assert report["backfilled_fingerprints"] == 2
    assert report["backfilled_embeddings"] == 2


# ---------------------------------------------------------------------------
# Tests 2 & 3 -- exact-title cross-empire duplicate
# ---------------------------------------------------------------------------


def _title_dup_dataset() -> FakeFirestore:
    chola = _empire("chola-empire", "Chola Empire")
    pandya = _empire("pandya-dynasty", "Pandya Dynasty")
    high = _story(
        "chola-voice", "chola-empire", "  The Voice of the Valampuri", qa_score=0.95
    )
    low = _story(
        "pandya-voice", "pandya-dynasty", "the voice of the valampuri  ", qa_score=0.80
    )
    memories = {
        "chola-voice": _memory_row(
            "chola-voice",
            "chola-empire",
            "  The Voice of the Valampuri",
            qa_score=0.95,
            embedding=[1.0, 0.0],
        ),
        "pandya-voice": _memory_row(
            "pandya-voice",
            "pandya-dynasty",
            "the voice of the valampuri  ",
            qa_score=0.80,
            embedding=[0.0, 1.0],
        ),
    }
    return FakeFirestore(
        empires=[chola, pandya],
        stories_by_empire={
            "chola-empire": [high],
            "pandya-dynasty": [low],
        },
        memories=memories,
    )


@pytest.mark.asyncio
async def test_exact_title_cross_empire_pair_clusters_report_only(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_fs = _title_dup_dataset()
    monkeypatch.setattr(job, "FirestoreService", lambda *_a, **_kw: fake_fs)
    monkeypatch.setattr(job, "GeminiClient", make_fake_gemini_client({}))
    report_path = tmp_path / "report2.json"
    monkeypatch.setenv("JOB_REPORT_PATH", str(report_path))
    monkeypatch.delenv("JOB_APPLY", raising=False)

    exit_code = await job.main()

    assert exit_code == 0
    assert fake_fs.update_story_calls == []

    report = json.loads(report_path.read_text())
    assert len(report["clusters"]) == 1
    cluster = report["clusters"][0]
    assert cluster["kept"]["story_id"] == "chola-voice"
    assert {r["story_id"] for r in cluster["retired"]} == {"pandya-voice"}
    assert "exact_title" in cluster["edge_reasons"]
    assert report["total_retired"] == 1


@pytest.mark.asyncio
async def test_apply_retires_lower_qa_score_story_of_duplicate_pair(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_fs = _title_dup_dataset()
    monkeypatch.setattr(job, "FirestoreService", lambda *_a, **_kw: fake_fs)
    monkeypatch.setattr(job, "GeminiClient", make_fake_gemini_client({}))
    report_path = tmp_path / "report3.json"
    monkeypatch.setenv("JOB_REPORT_PATH", str(report_path))
    monkeypatch.setenv("JOB_APPLY", "1")

    exit_code = await job.main()

    assert exit_code == 0
    assert fake_fs.update_story_calls == [
        ("pandya-voice", {"generation_status": "retired"})
    ]


# ---------------------------------------------------------------------------
# Test 4 -- within-empire vs cross-empire thresholds
# ---------------------------------------------------------------------------


def _threshold_dataset() -> FakeFirestore:
    chola = _empire("chola-empire", "Chola Empire")
    pandya = _empire("pandya-dynasty", "Pandya Dynasty")
    # Within pair at 0.94 (above the 0.93 default); cross pair at 0.88
    # (below the 0.935 default, reachable only via the env override).
    delta_within = math.sqrt(1 - 0.94**2)
    delta_cross = math.sqrt(1 - 0.88**2)
    w1_vec = [1.0, 0.0, 0.0, 0.0]
    w2_vec = [0.94, delta_within, 0.0, 0.0]
    c1_vec = [0.0, 0.0, 1.0, 0.0]
    c2_vec = [0.0, 0.0, 0.88, delta_cross]

    w1 = _story("w1", "chola-empire", "Within Story One", qa_score=0.9)
    w2 = _story("w2", "chola-empire", "Within Story Two", qa_score=0.7)
    c1 = _story("c1", "chola-empire", "Cross Story One", qa_score=0.9)
    c2 = _story("c2", "pandya-dynasty", "Cross Story Two", qa_score=0.7)

    memories = {
        "w1": _memory_row(
            "w1", "chola-empire", "Within Story One", qa_score=0.9, embedding=w1_vec
        ),
        "w2": _memory_row(
            "w2", "chola-empire", "Within Story Two", qa_score=0.7, embedding=w2_vec
        ),
        "c1": _memory_row(
            "c1", "chola-empire", "Cross Story One", qa_score=0.9, embedding=c1_vec
        ),
        "c2": _memory_row(
            "c2", "pandya-dynasty", "Cross Story Two", qa_score=0.7, embedding=c2_vec
        ),
    }
    return FakeFirestore(
        empires=[chola, pandya],
        stories_by_empire={
            "chola-empire": [w1, w2, c1],
            "pandya-dynasty": [c2],
        },
        memories=memories,
    )


@pytest.mark.asyncio
async def test_within_empire_clusters_at_default_cross_empire_needs_lower_threshold(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_fs = _threshold_dataset()
    monkeypatch.setattr(job, "FirestoreService", lambda *_a, **_kw: fake_fs)
    monkeypatch.setattr(job, "GeminiClient", make_fake_gemini_client({}))
    monkeypatch.delenv("JOB_APPLY", raising=False)
    monkeypatch.delenv("JOB_DEDUP_CROSS_EMPIRE_THRESHOLD", raising=False)

    report_path_default = tmp_path / "report4a.json"
    monkeypatch.setenv("JOB_REPORT_PATH", str(report_path_default))
    await job.main()
    report = json.loads(report_path_default.read_text())

    all_members = {sid for c in report["clusters"] for sid in _cluster_member_ids(c)}
    assert all_members == {"w1", "w2"}
    within_cluster = next(
        c for c in report["clusters"] if "w1" in _cluster_member_ids(c)
    )
    assert within_cluster["kept"]["story_id"] == "w1"
    assert {r["story_id"] for r in within_cluster["retired"]} == {"w2"}

    report_path_lowered = tmp_path / "report4b.json"
    monkeypatch.setenv("JOB_REPORT_PATH", str(report_path_lowered))
    monkeypatch.setenv("JOB_DEDUP_CROSS_EMPIRE_THRESHOLD", "0.85")
    await job.main()
    report2 = json.loads(report_path_lowered.read_text())

    all_members2 = {sid for c in report2["clusters"] for sid in _cluster_member_ids(c)}
    assert all_members2 == {"w1", "w2", "c1", "c2"}
    cross_cluster = next(
        c for c in report2["clusters"] if "c1" in _cluster_member_ids(c)
    )
    assert cross_cluster["kept"]["story_id"] == "c1"
    assert {r["story_id"] for r in cross_cluster["retired"]} == {"c2"}


# ---------------------------------------------------------------------------
# Test 5 -- scope=within_empire
# ---------------------------------------------------------------------------


def _scope_dataset() -> FakeFirestore:
    chola = _empire("chola-empire", "Chola Empire")
    pandya = _empire("pandya-dynasty", "Pandya Dynasty")
    sim1 = _story("sim1", "chola-empire", "Sim Story Alpha", qa_score=0.9)
    sim2 = _story("sim2", "pandya-dynasty", "Sim Story Beta", qa_score=0.7)
    t1 = _story("t1", "chola-empire", "Shared Title Story", qa_score=0.85)
    t2 = _story("t2", "pandya-dynasty", "shared title story", qa_score=0.6)

    memories = {
        "sim1": _memory_row(
            "sim1",
            "chola-empire",
            "Sim Story Alpha",
            qa_score=0.9,
            embedding=[1.0, 0.0, 0.0, 0.0],
        ),
        "sim2": _memory_row(
            "sim2",
            "pandya-dynasty",
            "Sim Story Beta",
            qa_score=0.7,
            embedding=[1.0, 0.0, 0.0, 0.0],
        ),
        "t1": _memory_row(
            "t1",
            "chola-empire",
            "Shared Title Story",
            qa_score=0.85,
            embedding=[0.0, 0.0, 1.0, 0.0],
        ),
        "t2": _memory_row(
            "t2",
            "pandya-dynasty",
            "shared title story",
            qa_score=0.6,
            embedding=[0.0, 0.0, 0.0, 1.0],
        ),
    }
    return FakeFirestore(
        empires=[chola, pandya],
        stories_by_empire={
            "chola-empire": [sim1, t1],
            "pandya-dynasty": [sim2, t2],
        },
        memories=memories,
    )


@pytest.mark.asyncio
async def test_within_empire_scope_ignores_cross_similarity_keeps_title_matches(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_fs = _scope_dataset()
    monkeypatch.setattr(job, "FirestoreService", lambda *_a, **_kw: fake_fs)
    monkeypatch.setattr(job, "GeminiClient", make_fake_gemini_client({}))
    report_path = tmp_path / "report5.json"
    monkeypatch.setenv("JOB_REPORT_PATH", str(report_path))
    monkeypatch.setenv("JOB_DEDUP_SCOPE", "within_empire")
    monkeypatch.delenv("JOB_APPLY", raising=False)

    await job.main()

    report = json.loads(report_path.read_text())
    all_members = {sid for c in report["clusters"] for sid in _cluster_member_ids(c)}
    assert "sim1" not in all_members
    assert "sim2" not in all_members
    assert {"t1", "t2"}.issubset(all_members)

    title_cluster = next(
        c for c in report["clusters"] if "t1" in _cluster_member_ids(c)
    )
    assert "exact_title" in title_cluster["edge_reasons"]


# ---------------------------------------------------------------------------
# Test 6 -- union-find transitivity
# ---------------------------------------------------------------------------


def _transitivity_dataset() -> FakeFirestore:
    chola = _empire("chola-empire", "Chola Empire")

    def _vec(deg: float) -> list[float]:
        rad = math.radians(deg)
        return [math.cos(rad), math.sin(rad)]

    a = _story("a", "chola-empire", "Story Alpha", qa_score=0.75)
    b = _story("b", "chola-empire", "Story Beta", qa_score=0.95)
    c = _story("c", "chola-empire", "Story Gamma", qa_score=0.60)

    memories = {
        "a": _memory_row(
            "a", "chola-empire", "Story Alpha", qa_score=0.75, embedding=_vec(0)
        ),
        "b": _memory_row(
            "b", "chola-empire", "Story Beta", qa_score=0.95, embedding=_vec(20)
        ),
        "c": _memory_row(
            "c", "chola-empire", "Story Gamma", qa_score=0.60, embedding=_vec(40)
        ),
    }
    return FakeFirestore(
        empires=[chola],
        stories_by_empire={"chola-empire": [a, b, c]},
        memories=memories,
    )


@pytest.mark.asyncio
async def test_union_find_transitivity_merges_chain_into_single_cluster(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_fs = _transitivity_dataset()
    monkeypatch.setattr(job, "FirestoreService", lambda *_a, **_kw: fake_fs)
    monkeypatch.setattr(job, "GeminiClient", make_fake_gemini_client({}))
    report_path = tmp_path / "report6.json"
    monkeypatch.setenv("JOB_REPORT_PATH", str(report_path))
    monkeypatch.delenv("JOB_APPLY", raising=False)

    await job.main()

    report = json.loads(report_path.read_text())
    assert len(report["clusters"]) == 1
    cluster = report["clusters"][0]
    assert cluster["kept"]["story_id"] == "b"
    assert {r["story_id"] for r in cluster["retired"]} == {"a", "c"}
