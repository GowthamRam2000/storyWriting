"""Tests for the season-catalog wave planner (storyCatalog director agent)."""

from __future__ import annotations

import json
from typing import Any

import pytest

from app.config import Settings
from app.models.empire import Empire
from app.pipeline import catalog
from app.pipeline.nodes import _title_shape_label


def _default_empire(empire_id: str = "chola-empire") -> Empire:
    return Empire(
        id=empire_id,
        name="Chola Empire",
        time_period="c. 300 BCE - 1279 CE",
        region="South India",
        overview="A maritime empire of temples, ships, and bronze art.",
        period_context="Verified facts about bronze casting and temple building.",
        settings_menu=["bronze workshop", "harbor market", "temple courtyard"],
        tags=["maritime", "bronze", "temple"],
    )


class FakeCatalogFirestore:
    """Canned empire/memory/catalog rows; records create_catalog_entries payloads."""

    def __init__(
        self,
        *,
        empire: Empire | None = None,
        memories: list[dict[str, Any]] | None = None,
        catalog_entries: list[dict[str, Any]] | None = None,
    ) -> None:
        self.empire = empire or _default_empire()
        self.memories = memories or []
        self.catalog_entries = catalog_entries or []
        self.created: list[dict[str, Any]] = []

    async def get_empire(self, empire_id: str) -> Empire | None:
        return self.empire if empire_id == self.empire.id else None

    async def list_story_memories_by_empire(
        self, empire_id: str, limit: int = 100
    ) -> list[dict[str, Any]]:
        return list(self.memories)

    async def list_story_memories(self, limit: int = 100) -> list[dict[str, Any]]:
        return []

    async def list_catalog_entries(
        self,
        empire_id: str | None = None,
        status: str | None = None,
        limit: int = 200,
    ) -> list[dict[str, Any]]:
        return list(self.catalog_entries)

    async def create_catalog_entries(self, entries: list[dict[str, Any]]) -> None:
        self.created.extend(entries)


class FakeCatalogGemini:
    """Deterministic distinct one-hot-ish vectors, seeded by call-order index.

    The index counter lives on the instance so it keeps advancing across an
    initial round and a repair round within the same plan_catalog_wave call,
    keeping every generated candidate vector orthogonal to every other one.
    """

    _DIM = 16

    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        self._next_index = 0

    async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
        vectors = []
        for _text in texts:
            vec = [0.0] * self._DIM
            vec[self._next_index % self._DIM] = 1.0
            self._next_index += 1
            vectors.append(vec)
        return vectors


class _DirectorScript:
    """Stateful fake for catalog._generate_text_model: one canned response per call."""

    def __init__(self, responses: list[dict[str, Any]]) -> None:
        self.responses = responses
        self.call_count = 0

    async def __call__(self, **_kwargs: Any) -> str:
        idx = min(self.call_count, len(self.responses) - 1)
        self.call_count += 1
        return json.dumps(self.responses[idx])


def _entry(
    title: str,
    role: str,
    conflict_engine: str,
    resolution_mode: str,
    *,
    blurb: str | None = None,
) -> dict[str, Any]:
    return {
        "title": title,
        "subtitle": f"A tale of {role}",
        "blurb": blurb
        or f"{title} follows a {role} who must act before the harvest festival.",
        "premise": {
            "protagonist": {
                "name": "Kavi",
                "age": 12,
                "role": role,
                "want": "to prove herself",
                "fear": "being sent away",
                "flaw": "stubbornness",
            }
        },
        "story_engine": {
            "social_world": f"{role} household",
            "conflict_engine": conflict_engine,
            "resolution_mode": resolution_mode,
            "authority_mode": "none",
            "narrative_shape": "journey",
            "narration_style": "brisk adventure",
            "ending_register": "warm",
            "emotional_core": "wonder",
            "title_shape": "other",
        },
        "cost_of_victory": None,
        "distinctive_image_seed": f"image seed for {title}",
    }


# ---------------------------------------------------------------------------
# _title_shape_label
# ---------------------------------------------------------------------------


def test_title_shape_label_matches_x_of_the_y() -> None:
    assert _title_shape_label("The Bell of the River") == "the_x_of_the_y"


def test_title_shape_label_matches_hyphenated_x() -> None:
    assert _title_shape_label("The Salt-Bloom of Granite") == "the_x_of_the_y"


def test_title_shape_label_rejects_non_the_opening() -> None:
    assert _title_shape_label("Low Tide at Korkai") == "other"


def test_title_shape_label_rejects_and_conjunction() -> None:
    assert _title_shape_label("The River and the Bell") == "other"


# ---------------------------------------------------------------------------
# plan_catalog_wave
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_plan_catalog_wave_happy_path_persists_full_wave(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entries = [
        _entry(
            "The Bell of the River",
            "temple apprentice",
            "a missing mold",
            "public proof",
        ),
        _entry("Low Tide at Korkai", "pearl diver", "a lost boat", "rescue at sea"),
        _entry(
            "A Promise at Harvest",
            "farmer's daughter",
            "a broken vow",
            "reconciliation",
        ),
        _entry("The Weaver's Silence", "weaver", "a torn loom", "private fix"),
        _entry(
            "What the Elephant Knew", "mahout's son", "a runaway elephant", "a journey"
        ),
        _entry(
            "Salt on the Wind",
            "salt trader",
            "a spoiled cargo",
            "a festival mishap righted",
        ),
    ]
    script = _DirectorScript([{"entries": entries}])

    firestore = FakeCatalogFirestore()
    monkeypatch.setattr(catalog, "FirestoreService", lambda _settings: firestore)
    monkeypatch.setattr(catalog, "GeminiClient", FakeCatalogGemini)
    monkeypatch.setattr(catalog, "_generate_text_model", script)

    settings = Settings(catalog_min_wave_size=4)
    result = await catalog.plan_catalog_wave(
        "chola-empire", wave_size=6, settings=settings
    )

    assert script.call_count == 1  # no repair round needed
    assert len(result) == 6
    assert len(firestore.created) == 6

    wave_ids = {e["wave_id"] for e in firestore.created}
    assert len(wave_ids) == 1

    ids = {e["id"] for e in firestore.created}
    assert len(ids) == 6

    for created_entry in firestore.created:
        assert created_entry["status"] == "planned"
        assert created_entry["empire_id"] == "chola-empire"
        assert created_entry["directive_attempts"] == 0
        assert created_entry["consumed_by_story_id"] is None
        assert created_entry["fingerprint"]
        assert created_entry["embedding"]

    fingerprints = {e["fingerprint"] for e in firestore.created}
    assert len(fingerprints) == 6


@pytest.mark.asyncio
async def test_plan_catalog_wave_drops_title_collision_then_repairs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    memories = [{"title": "The Bronze Bell", "protagonist_role": "bronze apprentice"}]

    colliding_round = [
        _entry(
            "The Bronze Bell", "bronze apprentice", "a false accusation", "public proof"
        ),
        _entry("Low Tide at Korkai", "pearl diver", "a lost boat", "rescue at sea"),
    ]
    repaired_round = [
        _entry(
            "The Kite That Would Not Fall",
            "kite maker",
            "a broken frame",
            "a private fix",
        ),
    ]
    script = _DirectorScript(
        [{"entries": colliding_round}, {"entries": repaired_round}]
    )

    firestore = FakeCatalogFirestore(memories=memories)
    monkeypatch.setattr(catalog, "FirestoreService", lambda _settings: firestore)
    monkeypatch.setattr(catalog, "GeminiClient", FakeCatalogGemini)
    monkeypatch.setattr(catalog, "_generate_text_model", script)

    settings = Settings(catalog_min_wave_size=1)
    result = await catalog.plan_catalog_wave(
        "chola-empire", wave_size=2, settings=settings
    )

    assert script.call_count == 2  # initial round + one repair round
    titles = {e["title"] for e in result}
    assert "The Bronze Bell" not in titles
    assert "Low Tide at Korkai" in titles
    assert "The Kite That Would Not Fall" in titles
    assert len(firestore.created) == 2


@pytest.mark.asyncio
async def test_plan_catalog_wave_short_when_repair_still_collides_on_fingerprint(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    memories = [
        {
            "title": "The Salt Road",
            "protagonist_role": "salt trader",
            "fingerprint": "salt trader|a spoiled cargo|a festival mishap righted",
        }
    ]

    colliding_round = [
        _entry(
            "Salt on the Wind",
            "salt trader",
            "a spoiled cargo",
            "a festival mishap righted",
        ),
    ]
    still_colliding_repair = [
        _entry(
            "Cargo of the Tide",
            "salt trader",
            "a spoiled cargo",
            "a festival mishap righted",
        ),
    ]
    script = _DirectorScript(
        [{"entries": colliding_round}, {"entries": still_colliding_repair}]
    )

    firestore = FakeCatalogFirestore(memories=memories)
    monkeypatch.setattr(catalog, "FirestoreService", lambda _settings: firestore)
    monkeypatch.setattr(catalog, "GeminiClient", FakeCatalogGemini)
    monkeypatch.setattr(catalog, "_generate_text_model", script)

    settings = Settings(catalog_min_wave_size=1)
    result = await catalog.plan_catalog_wave(
        "chola-empire", wave_size=1, settings=settings
    )

    assert script.call_count == 2
    assert result == []
    assert firestore.created == []


@pytest.mark.asyncio
async def test_plan_catalog_wave_drops_embedding_near_duplicate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class ConstantVectorGemini:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
            return [[1.0, 0.0, 0.0] for _ in texts]

    catalog_entries = [
        {
            "id": "existing-1",
            "title": "The Loom's Quiet Hour",
            "fingerprint": "weaver|a torn loom|private fix",
            "embedding": [1.0, 0.0, 0.0],
            "status": "planned",
        }
    ]
    near_duplicate = [
        _entry(
            "A Different Title Entirely", "dyer", "a spilled vat", "a private apology"
        ),
    ]
    script = _DirectorScript([{"entries": near_duplicate}, {"entries": []}])

    firestore = FakeCatalogFirestore(catalog_entries=catalog_entries)
    monkeypatch.setattr(catalog, "FirestoreService", lambda _settings: firestore)
    monkeypatch.setattr(catalog, "GeminiClient", ConstantVectorGemini)
    monkeypatch.setattr(catalog, "_generate_text_model", script)

    settings = Settings(catalog_min_wave_size=1, catalog_similarity_threshold=0.8)
    result = await catalog.plan_catalog_wave(
        "chola-empire", wave_size=1, settings=settings
    )

    assert result == []
    assert firestore.created == []


@pytest.mark.asyncio
async def test_plan_catalog_wave_enforces_title_shape_quota(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    initial_round = [
        _entry(
            "The Bell of the River",
            "temple apprentice",
            "a missing mold",
            "public proof",
        ),
        _entry("The Loom of the Delta", "weaver", "a torn loom", "private fix"),
        _entry("Low Tide at Korkai", "pearl diver", "a lost boat", "rescue at sea"),
        _entry(
            "A Promise at Harvest",
            "farmer's daughter",
            "a broken vow",
            "reconciliation",
        ),
        _entry(
            "What the Elephant Knew", "mahout's son", "a runaway elephant", "a journey"
        ),
        _entry(
            "Salt on the Wind",
            "salt trader",
            "a spoiled cargo",
            "a festival mishap righted",
        ),
    ]
    repaired_round = [
        _entry("A Quiet Kind of Courage", "dyer", "a spilled vat", "a private apology"),
    ]
    script = _DirectorScript([{"entries": initial_round}, {"entries": repaired_round}])

    firestore = FakeCatalogFirestore()
    monkeypatch.setattr(catalog, "FirestoreService", lambda _settings: firestore)
    monkeypatch.setattr(catalog, "GeminiClient", FakeCatalogGemini)
    monkeypatch.setattr(catalog, "_generate_text_model", script)

    settings = Settings(catalog_min_wave_size=1)
    # wave_size=6 -> title_shape_quota = max(1, 6 // 4) = 1
    result = await catalog.plan_catalog_wave(
        "chola-empire", wave_size=6, settings=settings
    )

    titles = {e["title"] for e in result}
    assert (
        "The Loom of the Delta" not in titles
    )  # second "The X of the Y" title rejected
    assert "The Bell of the River" in titles
    the_x_of_the_y_count = sum(
        1 for t in titles if _title_shape_label(t) == "the_x_of_the_y"
    )
    assert the_x_of_the_y_count <= 1


@pytest.mark.asyncio
async def test_plan_catalog_wave_raises_for_missing_empire(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    firestore = FakeCatalogFirestore()
    monkeypatch.setattr(catalog, "FirestoreService", lambda _settings: firestore)

    with pytest.raises(ValueError):
        await catalog.plan_catalog_wave("nonexistent-empire", wave_size=4)


# ---------------------------------------------------------------------------
# _ensure_catalog_wave (generate_remaining_stories job hook)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_ensure_catalog_wave_triggers_when_planned_below_minimum(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.jobs.generate_remaining_stories as job

    class ShortCatalogFirestore:
        async def list_catalog_entries(
            self,
            empire_id: str | None = None,
            status: str | None = None,
            limit: int = 50,
        ) -> list[dict[str, Any]]:
            return [{"id": f"planned-{i}"} for i in range(3)]

    calls: list[dict[str, Any]] = []

    async def fake_plan_catalog_wave(
        empire_id: str, wave_size: int | None = None, *, settings: Any = None
    ) -> list[dict[str, Any]]:
        calls.append({"empire_id": empire_id, "wave_size": wave_size})
        return [{"id": "new-1"}]

    monkeypatch.setattr(job, "plan_catalog_wave", fake_plan_catalog_wave)
    monkeypatch.setenv("JOB_CATALOG_MIN_UNCONSUMED", "5")

    await job._ensure_catalog_wave(ShortCatalogFirestore(), "chola-empire", Settings())

    assert len(calls) == 1
    assert calls[0]["empire_id"] == "chola-empire"


@pytest.mark.asyncio
async def test_ensure_catalog_wave_skips_when_planned_at_or_above_minimum(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.jobs.generate_remaining_stories as job

    class FullCatalogFirestore:
        async def list_catalog_entries(
            self,
            empire_id: str | None = None,
            status: str | None = None,
            limit: int = 50,
        ) -> list[dict[str, Any]]:
            return [{"id": f"planned-{i}"} for i in range(5)]

    calls: list[dict[str, Any]] = []

    async def fake_plan_catalog_wave(
        *_args: Any, **_kwargs: Any
    ) -> list[dict[str, Any]]:
        calls.append({})
        return []

    monkeypatch.setattr(job, "plan_catalog_wave", fake_plan_catalog_wave)
    monkeypatch.setenv("JOB_CATALOG_MIN_UNCONSUMED", "5")

    await job._ensure_catalog_wave(FullCatalogFirestore(), "chola-empire", Settings())

    assert calls == []


@pytest.mark.asyncio
async def test_ensure_catalog_wave_swallows_planning_exception(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.jobs.generate_remaining_stories as job

    class ShortCatalogFirestore:
        async def list_catalog_entries(
            self,
            empire_id: str | None = None,
            status: str | None = None,
            limit: int = 50,
        ) -> list[dict[str, Any]]:
            return []

    async def failing_plan_catalog_wave(
        *_args: Any, **_kwargs: Any
    ) -> list[dict[str, Any]]:
        raise RuntimeError("director model unavailable")

    monkeypatch.setattr(job, "plan_catalog_wave", failing_plan_catalog_wave)
    monkeypatch.setenv("JOB_CATALOG_MIN_UNCONSUMED", "5")

    # Must not raise.
    await job._ensure_catalog_wave(ShortCatalogFirestore(), "chola-empire", Settings())
