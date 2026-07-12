"""Unit tests for FirestoreService story-catalog methods against a fake db.

These exercise the payload-building logic only (defaults, timestamps, doc
id selection) since there is no Firestore emulator in this test suite;
transactional claim races are not covered here.
"""

from __future__ import annotations

from typing import Any

import pytest
from firebase_admin import firestore

from app.config import get_settings
from app.services.firestore import FirestoreService


class _FakeDocRef:
    def __init__(
        self, name: str, doc_id: str, store: dict[str, dict[str, Any]]
    ) -> None:
        self.name = name
        self.id = doc_id
        self._store = store

    def update(self, data: dict[str, Any]) -> None:
        self._store.setdefault(self.id, {}).update(data)


class _FakeBatch:
    def __init__(self) -> None:
        self.sets: list[tuple[_FakeDocRef, dict[str, Any], bool]] = []
        self.commits = 0

    def set(
        self, doc_ref: _FakeDocRef, payload: dict[str, Any], merge: bool = False
    ) -> None:
        self.sets.append((doc_ref, dict(payload), merge))

    def commit(self) -> None:
        self.commits += 1
        for doc_ref, payload, _merge in self.sets:
            doc_ref._store.setdefault(doc_ref.id, {}).update(payload)
        self.sets = []


class _FakeCollection:
    def __init__(self, name: str, store: dict[str, dict[str, Any]]) -> None:
        self.name = name
        self._store = store

    def document(self, doc_id: str) -> _FakeDocRef:
        return _FakeDocRef(self.name, doc_id, self._store)


class _FakeDb:
    def __init__(self) -> None:
        self.collections: dict[str, dict[str, dict[str, Any]]] = {}
        self.batches: list[_FakeBatch] = []

    def collection(self, name: str) -> _FakeCollection:
        store = self.collections.setdefault(name, {})
        return _FakeCollection(name, store)

    def batch(self) -> _FakeBatch:
        batch = _FakeBatch()
        self.batches.append(batch)
        return batch


def _make_service(monkeypatch: pytest.MonkeyPatch) -> tuple[FirestoreService, _FakeDb]:
    fake_db = _FakeDb()
    monkeypatch.setattr(FirestoreService, "_db", fake_db)
    return FirestoreService(get_settings()), fake_db


@pytest.mark.asyncio
async def test_create_catalog_entries_defaults_status_and_timestamps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service, fake_db = _make_service(monkeypatch)

    await service.create_catalog_entries(
        [
            {"id": "entry-1", "empire_id": "chola-empire", "title": "The Bronze Bell"},
            {"id": "entry-2", "empire_id": "chola-empire", "status": "generating"},
        ]
    )

    stored = fake_db.collections["storyCatalog"]
    assert stored["entry-1"]["status"] == "planned"
    assert stored["entry-1"]["created_at"] is firestore.SERVER_TIMESTAMP
    assert stored["entry-1"]["updated_at"] is firestore.SERVER_TIMESTAMP
    # An explicit status is left untouched (setdefault only fills the default).
    assert stored["entry-2"]["status"] == "generating"
    assert fake_db.batches[0].commits == 1


@pytest.mark.asyncio
async def test_create_catalog_entries_empty_list_is_a_noop(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service, fake_db = _make_service(monkeypatch)

    await service.create_catalog_entries([])

    assert fake_db.batches == []


@pytest.mark.asyncio
async def test_update_catalog_entry_sets_updated_at(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service, fake_db = _make_service(monkeypatch)

    await service.update_catalog_entry("entry-1", {"status": "generated"})

    stored = fake_db.collections["storyCatalog"]["entry-1"]
    assert stored["status"] == "generated"
    assert stored["updated_at"] is firestore.SERVER_TIMESTAMP


class _FakeAggValue:
    def __init__(self, value: int) -> None:
        self.value = value


class _FakeCountQuery:
    def __init__(self, value: int | None, error: Exception | None = None) -> None:
        self._value = value
        self._error = error

    def get(self) -> list[list[_FakeAggValue]]:
        if self._error is not None:
            raise self._error
        return [[_FakeAggValue(self._value or 0)]]


class _FakeDoc:
    def __init__(self, doc_id: str, data: dict[str, Any]) -> None:
        self.id = doc_id
        self._data = data

    def to_dict(self) -> dict[str, Any]:
        return self._data


class _FakeStoriesQuery:
    """Stub for the stories query chain used by _count_stories_by_empire."""

    def __init__(
        self,
        agg_value: int | None = None,
        agg_error: Exception | None = None,
        docs: list[_FakeDoc] | None = None,
    ) -> None:
        self._agg_value = agg_value
        self._agg_error = agg_error
        self._docs = docs or []
        self.selected_fields: list[str] | None = None

    def where(self, filter: Any) -> _FakeStoriesQuery:  # noqa: A002
        return self

    def count(self) -> _FakeCountQuery:
        return _FakeCountQuery(self._agg_value, self._agg_error)

    def select(self, field_paths: list[str]) -> _FakeStoriesQuery:
        self.selected_fields = field_paths
        return self

    def stream(self) -> list[_FakeDoc]:
        return self._docs


class _FakeDbWithStories:
    def __init__(self, stories_query: _FakeStoriesQuery) -> None:
        self._stories_query = stories_query

    def collection(self, name: str) -> Any:
        assert name == "stories"
        return self._stories_query


@pytest.mark.asyncio
async def test_count_stories_by_empire_uses_server_side_aggregate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service, _fake_db = _make_service(monkeypatch)
    query = _FakeStoriesQuery(agg_value=7)
    monkeypatch.setattr(FirestoreService, "_db", _FakeDbWithStories(query))

    assert service._count_stories_by_empire("chola-empire") == 7
    # The aggregate answered, so no document projection was streamed.
    assert query.selected_fields is None


@pytest.mark.asyncio
async def test_count_stories_by_empire_falls_back_to_projection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    docs = [
        _FakeDoc("s1", {"generation_status": "published"}),
        _FakeDoc("s2", {"generationStatus": "completed"}),
        _FakeDoc("s3", {"generation_status": "retired"}),
        _FakeDoc("s4", {}),
    ]
    query = _FakeStoriesQuery(agg_error=RuntimeError("no aggregate"), docs=docs)
    service, _fake_db = _make_service(monkeypatch)
    monkeypatch.setattr(FirestoreService, "_db", _FakeDbWithStories(query))

    assert service._count_stories_by_empire("chola-empire") == 2
    # The fallback must project away page content.
    assert query.selected_fields == ["generation_status", "generationStatus"]


class _FakeEmpiresQuery:
    def __init__(self, docs: list[_FakeDoc]) -> None:
        self._docs = docs

    def order_by(self, field: str) -> _FakeEmpiresQuery:
        return self

    def offset(self, value: int) -> _FakeEmpiresQuery:
        return self

    def limit(self, value: int) -> _FakeEmpiresQuery:
        return self

    def stream(self) -> list[_FakeDoc]:
        return self._docs


@pytest.mark.asyncio
async def test_list_empires_hydrates_live_counts_per_empire(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    empire_data = {
        "name": "Chola Empire",
        "time_period": "c. 300 BCE - 1279 CE",
        "region": "South India",
        "overview": "Masters of the sea.",
        "story_count": 3,
    }
    empire_docs = [
        _FakeDoc("chola-empire", dict(empire_data)),
        _FakeDoc("pandya-dynasty", dict(empire_data, name="Pandya Dynasty")),
    ]

    class _FakeDbWithEmpires:
        def collection(self, name: str) -> Any:
            assert name == "empires"
            return _FakeEmpiresQuery(empire_docs)

    counts = {"chola-empire": 20, "pandya-dynasty": 0}
    service, _fake_db = _make_service(monkeypatch)
    monkeypatch.setattr(FirestoreService, "_db", _FakeDbWithEmpires())
    monkeypatch.setattr(
        FirestoreService, "_count_collection", lambda self, name: len(empire_docs)
    )
    monkeypatch.setattr(
        FirestoreService,
        "_count_stories_by_empire",
        lambda self, empire_id: counts[empire_id],
    )

    items, total = await service.list_empires(limit=10, offset=0)

    assert total == 2
    by_id = {item.id: item for item in items}
    assert by_id["chola-empire"].published_story_count == 20
    # Live count exceeding the stored story_count bumps it.
    assert by_id["chola-empire"].story_count == 20
    assert by_id["pandya-dynasty"].published_story_count == 0
    assert by_id["pandya-dynasty"].story_count == 3
