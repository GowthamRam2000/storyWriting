"""Router contract tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.config import get_settings
from app.dependencies import get_sarvam_client
from app.main import app
from tests.conftest import FakeFirestoreService


class FakeSarvamClient:
    def __init__(self, answer: str = "He is fictional, but the craft is historical.") -> None:
        self.answer = answer
        self.calls: list[dict[str, object]] = []

    async def chat(self, messages: list[dict[str, str]], **kwargs: object) -> str:
        self.calls.append({"messages": messages, **kwargs})
        return self.answer


class MissingKeySarvamClient:
    async def chat(self, messages: list[dict[str, str]], **kwargs: object) -> str:
        raise RuntimeError("SARVAM_API_KEY is not configured")


def test_health(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_health_ready(client: TestClient) -> None:
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    assert response.json()["ready"] is True


def test_list_empires_returns_paginated_items(client: TestClient) -> None:
    response = client.get("/api/v1/empires")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["id"] == "chola-empire"


def test_get_empire_returns_empire_with_stories(client: TestClient) -> None:
    response = client.get("/api/v1/empires/chola-empire")
    assert response.status_code == 200
    data = response.json()
    assert data["empire"]["id"] == "chola-empire"
    assert data["stories"][0]["id"] == "story-1"


def test_get_story_returns_full_story(client: TestClient) -> None:
    response = client.get("/api/v1/stories/story-1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "story-1"
    assert data["empireId"] == "chola-empire"


def test_reader_qa_answers_without_story_context(client: TestClient) -> None:
    fake_sarvam = FakeSarvamClient()

    async def override_sarvam() -> FakeSarvamClient:
        return fake_sarvam

    app.dependency_overrides[get_sarvam_client] = override_sarvam
    response = client.post(
        "/api/v1/stories/story-1/reader-qa",
        json={"question": "Is Kannan a real person?", "pageNumber": 2},
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "He is fictional, but the craft is historical."
    assert response.json()["dailyRemaining"] == 29
    call = fake_sarvam.calls[0]
    messages = call["messages"]
    assert isinstance(messages, list)
    packed_context = "\n".join(message["content"] for message in messages)
    assert "The Bronze Messenger" not in packed_context
    assert "Page 2" not in packed_context
    assert "Answer only questions about the story" in packed_context


def test_reader_qa_reports_missing_sarvam_config(client: TestClient) -> None:
    get_settings().sarvam_api_key = ""

    async def override_sarvam() -> MissingKeySarvamClient:
        return MissingKeySarvamClient()

    app.dependency_overrides[get_sarvam_client] = override_sarvam
    response = client.post(
        "/api/v1/stories/story-1/reader-qa",
        json={"question": "What is happening here?"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Reader Q&A is not configured"


def test_reader_qa_enforces_daily_user_limit(client: TestClient) -> None:
    get_settings().reader_qa_daily_limit = 1
    fake_sarvam = FakeSarvamClient()

    async def override_sarvam() -> FakeSarvamClient:
        return fake_sarvam

    app.dependency_overrides[get_sarvam_client] = override_sarvam
    first = client.post(
        "/api/v1/stories/story-1/reader-qa",
        json={"question": "What did Chola ships trade?"},
    )
    second = client.post(
        "/api/v1/stories/story-1/reader-qa",
        json={"question": "What is a mandapam?"},
    )

    assert first.status_code == 200
    assert first.json()["dailyRemaining"] == 0
    assert second.status_code == 429
    assert second.json()["detail"] == "Daily Q&A limit reached"
    assert len(fake_sarvam.calls) == 1


def test_verify_token_accepts_firebase_id_token(client: TestClient) -> None:
    response = client.post("/api/v1/auth/verify", json={"idToken": "valid-token"})
    assert response.status_code == 200
    assert response.json() == {
        "uid": "user-1",
        "email": "reader@example.com",
        "verified": True,
    }


def test_progress_can_be_saved_for_authenticated_user(
    client: TestClient,
    fake_firestore: FakeFirestoreService,
) -> None:
    response = client.patch(
        "/api/v1/me/progress/story-1",
        json={"lastPageRead": 3, "isCompleted": False, "bookmarks": [1, 3]},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["userId"] == "user-1"
    assert data["lastPageRead"] == 3
    assert fake_firestore.progress["user-1:story-1"].bookmarks == [1, 3]


def test_admin_seed_empires_uses_admin_key_and_safe_dependency_override(
    client: TestClient,
    fake_firestore: FakeFirestoreService,
) -> None:
    response = client.post(
        "/admin/seed/empires", headers={"X-Admin-API-Key": "test-admin-key"}
    )
    assert response.status_code == 200
    assert response.json()["seeded"] == 18
    assert len(fake_firestore.empires) == 18


def test_admin_seed_empires_forbidden_without_key(client: TestClient) -> None:
    response = client.post("/admin/seed/empires")
    assert response.status_code == 403
