"""Who may use the owl, how much anyone may ask for, and account deletion."""

from __future__ import annotations

from collections.abc import Iterator
from types import SimpleNamespace
from typing import Any

import pytest
from fastapi.testclient import TestClient
from starlette.requests import Request

from app.config import get_settings
from app.dependencies import get_sarvam_client, verify_firebase_token
from app.main import app
from app.middleware import client_key
from app.services.firestore import FirestoreService
from app.services.storage import StorageService
from tests.conftest import FakeAuthService, FakeFirestoreService

ASK = "/api/v1/stories/story-1/reader-qa"
QUESTION = {"question": "Who was Kannan?", "empireId": "chola-empire"}


class FakeSarvam:
    def __init__(self) -> None:
        self.calls = 0

    async def chat(self, *args: Any, **kwargs: Any) -> str:
        self.calls += 1
        return "An apprentice in Thanjavur."


@pytest.fixture
def sarvam(client: TestClient) -> FakeSarvam:
    fake = FakeSarvam()

    async def override() -> FakeSarvam:
        return fake

    app.dependency_overrides[get_sarvam_client] = override
    return fake


@pytest.fixture
def restore_limits() -> Iterator[None]:
    settings = get_settings()
    names = (
        "public_requests_per_minute",
        "public_stories_per_hour",
        "reader_qa_site_daily_limit",
    )
    before = {name: getattr(settings, name) for name in names}
    yield
    for name, value in before.items():
        setattr(settings, name, value)


@pytest.mark.parametrize(
    "profile",
    [
        None,
        {"ageBand": "13_17", "consentVersion": "2026-12"},
        {"ageBand": "under_13", "consentVersion": "2026-07"},
        {"ageBand": "18_plus", "consentVersion": "2026-07"},
        {"ageBand": "18_plus"},
    ],
)
def test_owl_refuses_accounts_without_current_adult_consent(
    client: TestClient,
    fake_firestore: FakeFirestoreService,
    sarvam: FakeSarvam,
    profile: dict[str, Any] | None,
) -> None:
    fake_firestore.user_profiles = {"user-1": profile} if profile else {}
    assert client.post(ASK, json=QUESTION).status_code == 403
    assert client.get(f"{ASK}/starters?page=1").status_code == 403
    assert sarvam.calls == 0
    assert fake_firestore.reader_qa_usage == {}


def test_owl_refuses_unconfirmed_email(client: TestClient, sarvam: FakeSarvam) -> None:
    async def unconfirmed() -> dict[str, object]:
        return {"uid": "user-1", "email": "reader@example.com", "verified": False}

    app.dependency_overrides[verify_firebase_token] = unconfirmed
    response = client.post(ASK, json=QUESTION)
    assert response.status_code == 403
    assert "email" in response.json()["detail"]
    assert sarvam.calls == 0


@pytest.mark.usefixtures("restore_limits")
def test_owl_stops_at_the_site_limit(
    client: TestClient, fake_firestore: FakeFirestoreService, sarvam: FakeSarvam
) -> None:
    get_settings().reader_qa_site_daily_limit = 2
    assert client.post(ASK, json=QUESTION).status_code == 200
    fake_firestore.user_profiles["user-2"] = dict(
        fake_firestore.user_profiles["user-1"]
    )

    async def second_reader() -> dict[str, object]:
        return {"uid": "user-2", "email": "two@example.com", "verified": True}

    app.dependency_overrides[verify_firebase_token] = second_reader
    assert client.post(ASK, json=QUESTION).status_code == 200
    refused = client.post(ASK, json=QUESTION)
    assert refused.status_code == 429
    assert "tomorrow" in refused.json()["detail"]
    assert sarvam.calls == 2


def test_reader_can_clear_conversation(
    client: TestClient, fake_firestore: FakeFirestoreService
) -> None:
    fake_firestore.reader_qa_threads["user-1__story-1"] = {"messages": []}
    fake_firestore.reader_qa_threads["user-2__story-1"] = {"messages": []}
    # Children keep the right to delete even though they can no longer ask.
    fake_firestore.user_profiles = {"user-1": {"ageBand": "under_13"}}
    assert client.delete(f"{ASK}/thread").status_code == 204
    assert list(fake_firestore.reader_qa_threads) == ["user-2__story-1"]


def test_delete_account_removes_data_and_sign_in(
    client: TestClient, fake_firestore: FakeFirestoreService
) -> None:
    FakeAuthService.deleted = []
    assert client.delete("/api/v1/me").status_code == 204
    assert fake_firestore.deleted_users == ["user-1"]
    assert FakeAuthService.deleted == ["user-1"]


@pytest.mark.asyncio
async def test_delete_user_data_covers_every_collection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    deleted: list[str] = []

    class Ref(SimpleNamespace):
        def delete(self) -> None:
            deleted.append(self.path)

    class Collection:
        def __init__(self, name: str) -> None:
            self.name = name

        def document(self, doc_id: str) -> Ref:
            return Ref(path=f"{self.name}/{doc_id}")

        def where(self, *, filter: Any) -> Collection:
            assert (filter.field_path, filter.value) == ("user_id", "u1")
            return self

        def stream(self) -> list[Any]:
            return [SimpleNamespace(reference=self.document("u1-doc"))]

    # On the class: the handle is shared, so setting it on an instance would be
    # ignored and the deletes would go to the real database.
    monkeypatch.setattr(FirestoreService, "_db", SimpleNamespace(collection=Collection))
    await FirestoreService().delete_user_data("u1")
    assert set(deleted) == {
        "progress/u1-doc",
        "readerQaThreads/u1-doc",
        "readerQaUsage/u1-doc",
        "bookmarks/u1",
        "progress/u1",
        "users/u1",
    }
    assert deleted[-1] == "users/u1"


@pytest.mark.usefixtures("restore_limits")
def test_story_limit_is_per_visitor_and_keeps_cors_headers(client: TestClient) -> None:
    get_settings().public_stories_per_hour = 2
    first, second, third = (f"/api/v1/stories/story-{n}" for n in (1, 2, 3))
    one = {"X-Forwarded-For": "9.9.9.9, 1.1.1.1", "Origin": "http://localhost:3000"}
    # Changing the made-up part of the header must not buy a fresh allowance.
    same = {**one, "X-Forwarded-For": "8.8.8.8, 1.1.1.1"}
    assert client.get(first, headers=one).status_code == 200
    assert client.get(second, headers=same).status_code != 429
    refused = client.get(third, headers=one)
    assert refused.status_code == 429
    assert int(refused.headers["retry-after"]) > 0
    assert refused.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert client.get(third, headers={"X-Forwarded-For": "2.2.2.2"}).status_code != 429


@pytest.mark.usefixtures("restore_limits")
def test_a_story_and_its_parts_count_once(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def nothing_stored(self: StorageService, blob_name: str) -> None:
        return None

    monkeypatch.setattr(StorageService, "_read_json", nothing_stored)
    get_settings().public_stories_per_hour = 1
    url = "/api/v1/stories/story-1"
    parts = (url, f"{url}/", f"{url}/audio", f"{url}/text/ta", f"{url}/pages/1", url)
    assert 429 not in {client.get(part).status_code for part in parts}
    assert client.get("/api/v1/stories/story-2/audio").status_code == 429


@pytest.mark.usefixtures("restore_limits")
def test_whole_story_listings_cost_more_than_summaries(client: TestClient) -> None:
    get_settings().public_stories_per_hour = 60
    url = "/api/v1/empires/chola-empire"
    assert client.get(url).status_code == 200
    assert client.get(url).status_code == 429
    assert client.get(f"{url}?summary=true").status_code == 200


@pytest.mark.usefixtures("restore_limits")
def test_images_and_health_are_never_limited(client: TestClient) -> None:
    get_settings().public_requests_per_minute = 1
    assert [client.get("/health").status_code for _ in range(3)] == [200] * 3
    statuses = {client.get("/api/v1/images/none.jpg").status_code for _ in range(3)}
    assert 429 not in statuses


def test_ipv6_visitors_are_grouped_by_network() -> None:
    def key(address: str) -> str:
        headers = [(b"x-forwarded-for", address.encode())]
        return client_key(Request({"type": "http", "headers": headers}))

    assert key("2001:db8:1:2::1") == key("2001:db8:1:2:ffff::9")
    assert key("2001:db8:1:2::1") != key("2001:db8:1:3::1")


def test_api_asks_crawlers_to_stay_out(client: TestClient) -> None:
    assert "Disallow: /" in client.get("/robots.txt").text
