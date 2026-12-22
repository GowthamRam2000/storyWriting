"""Pytest fixtures and dependency overrides."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.dependencies import (
    get_auth_service,
    get_firestore_service,
    verify_firebase_token,
)
from app.main import app
from app.middleware import reset_rate_limits
from app.models.empire import Empire
from app.models.page import Page
from app.models.story import Story, StoryIndexItem
from app.models.user import UserProgress
from app.routers import reader_qa
from app.services.firestore import LIVE_STORY_STATUSES


class FakeFirestoreService:
    def __init__(self) -> None:
        self.user_profiles: dict[str, dict[str, Any]] = {
            "user-1": {"ageBand": "18_plus", "consentVersion": "2026-12"}
        }
        self.deleted_users: list[str] = []
        self.empires: dict[str, Empire] = {
            "chola-empire": Empire(
                id="chola-empire",
                name="Chola Empire",
                name_native="Chola",
                time_period="c. 300 BCE - 1279 CE",
                region="South India",
                capital=["Thanjavur", "Gangaikonda Cholapuram"],
                overview="A maritime empire known for temples, bronze art, and ocean trade.",
                story_count=20,
                published_story_count=1,
                tags=["maritime", "temple", "bronze"],
            )
        }
        self.stories: dict[str, Story] = {
            "story-1": Story(
                id="story-1",
                empire_id="chola-empire",
                title="The Bronze Messenger",
                target_age=14,
                summary="A young apprentice carries a secret through Thanjavur.",
                pages=[
                    Page(
                        number=1,
                        content=(
                            "Kannan waited near the bronze workshop while temple "
                            "bells sounded across Thanjavur."
                        ),
                    ),
                    Page(
                        number=2,
                        content=(
                            "His mentor explained that the story's messenger was "
                            "invented, though bronze casting was a real Chola craft."
                        ),
                    ),
                ],
                generation_status="published",
            )
        }
        self.progress: dict[str, UserProgress] = {}
        self.reader_qa_usage: dict[str, int] = {}
        self.reader_qa_threads: dict[str, dict[str, Any]] = {}
        self.reader_qa_page_starters: dict[str, dict[str, Any]] = {}
        self.page_starter_reads = 0

    async def create_empire(self, empire: Empire) -> None:
        self.empires[empire.id] = empire

    async def upsert_empire_content(self, empire: Empire) -> None:
        self.empires[empire.id] = empire

    async def get_empire(self, empire_id: str) -> Empire | None:
        return self.empires.get(empire_id)

    async def list_empires(
        self, limit: int = 100, offset: int = 0
    ) -> tuple[list[Empire], int]:
        values = sorted(self.empires.values(), key=lambda item: item.name)
        return values[offset : offset + limit], len(values)

    async def update_empire(self, empire_id: str, data: dict[str, Any]) -> None:
        empire = self.empires[empire_id]
        self.empires[empire_id] = empire.model_copy(update=data)

    async def create_story(self, story: Story) -> None:
        self.stories[story.id] = story

    async def get_story(self, story_id: str) -> Story | None:
        return self.stories.get(story_id)

    async def list_story_index(self) -> list[StoryIndexItem]:
        return [
            StoryIndexItem(id=s.id, empire_id=s.empire_id, title=s.title)
            for s in self.stories.values()
            if s.generation_status in LIVE_STORY_STATUSES
        ]

    async def list_stories_by_empire(
        self,
        empire_id: str,
        target_age: int | None = None,
        limit: int = 50,
        offset: int = 0,
        include_retired: bool = False,
    ) -> tuple[list[Story], int]:
        values = [
            story for story in self.stories.values() if story.empire_id == empire_id
        ]
        if target_age is not None:
            values = [story for story in values if story.target_age == target_age]
        if not include_retired:
            values = [
                story
                for story in values
                if story.generation_status in LIVE_STORY_STATUSES
            ]
        values = sorted(values, key=lambda item: item.title)
        return values[offset : offset + limit], len(values)

    async def get_progress(self, user_id: str, story_id: str) -> UserProgress | None:
        return self.progress.get(f"{user_id}:{story_id}")

    async def save_progress(self, progress: UserProgress) -> None:
        progress.updated_at = datetime.now(UTC)
        self.progress[f"{progress.user_id}:{progress.story_id}"] = progress

    async def consume_reader_qa_quota(
        self,
        user_id: str,
        *,
        daily_limit: int = 30,
        site_daily_limit: int = 1000,
        now: datetime | None = None,
    ) -> dict[str, object]:
        usage_date = (now or datetime.now(UTC)).date().isoformat()
        key = f"{user_id}:{usage_date}"
        count = self.reader_qa_usage.get(key, 0)
        site_count = sum(
            used
            for used_key, used in self.reader_qa_usage.items()
            if used_key.endswith(usage_date)
        )
        site_full = site_count >= site_daily_limit
        if count >= daily_limit or site_full:
            return {
                "allowed": False,
                "site_full": site_full and count < daily_limit,
                "count": count,
                "limit": daily_limit,
                "remaining": 0,
                "date": usage_date,
            }
        count += 1
        self.reader_qa_usage[key] = count
        return {
            "allowed": True,
            "count": count,
            "limit": daily_limit,
            "remaining": max(0, daily_limit - count),
            "date": usage_date,
        }

    async def refund_reader_qa_quota(
        self,
        user_id: str,
        *,
        now: datetime | None = None,
    ) -> None:
        usage_date = (now or datetime.now(UTC)).date().isoformat()
        key = f"{user_id}:{usage_date}"
        self.reader_qa_usage[key] = max(0, self.reader_qa_usage.get(key, 0) - 1)

    async def get_user_profile(self, user_id: str) -> dict[str, Any] | None:
        return self.user_profiles.get(user_id)

    async def delete_user_data(self, user_id: str) -> int:
        self.deleted_users.append(user_id)
        return 1

    async def delete_reader_qa_thread(self, user_id: str, story_id: str) -> None:
        self.reader_qa_threads.pop(f"{user_id}__{story_id}", None)

    async def get_reader_qa_thread(
        self, user_id: str, story_id: str
    ) -> dict[str, Any] | None:
        return self.reader_qa_threads.get(f"{user_id}__{story_id}")

    async def append_reader_qa_turns(
        self,
        user_id: str,
        story_id: str,
        turns: list[dict[str, Any]],
        *,
        summary: str | None = None,
        max_messages: int = 20,
    ) -> dict[str, Any]:
        key = f"{user_id}__{story_id}"
        existing = self.reader_qa_threads.get(key, {})
        messages = [*(existing.get("messages") or []), *turns]
        if max_messages > 0:
            messages = messages[-max_messages:]
        thread = {
            "user_id": user_id,
            "story_id": story_id,
            "messages": messages,
            "summary": summary if summary is not None else existing.get("summary"),
            "updated_at": datetime.now(UTC),
        }
        self.reader_qa_threads[key] = thread
        return thread


    async def get_reader_qa_page_starters(self, doc_id: str) -> dict[str, Any] | None:
        self.page_starter_reads += 1
        return self.reader_qa_page_starters.get(doc_id)

    async def set_reader_qa_page_starters(
        self, doc_id: str, payload: dict[str, Any]
    ) -> None:
        self.reader_qa_page_starters[doc_id] = dict(payload)


class FakeAuthService:
    deleted: list[str] = []

    async def delete_user(self, uid: str) -> None:
        self.deleted.append(uid)

    async def verify_token(self, token: str) -> dict[str, object]:
        if token != "valid-token":
            return {"uid": "", "email": "", "verified": False}
        return {"uid": "user-1", "email": "reader@example.com", "verified": True}


@pytest.fixture(autouse=True)
def reset_reader_qa_caches() -> Iterator[None]:
    reader_qa._reset_caches()
    reset_rate_limits()
    yield
    reader_qa._reset_caches()


@pytest.fixture
def fake_firestore() -> FakeFirestoreService:
    return FakeFirestoreService()


@pytest.fixture
def client(fake_firestore: FakeFirestoreService) -> Iterator[TestClient]:
    async def override_firestore() -> FakeFirestoreService:
        return fake_firestore

    async def override_auth() -> FakeAuthService:
        return FakeAuthService()

    async def override_token() -> dict[str, object]:
        return {"uid": "user-1", "email": "reader@example.com", "verified": True}

    app.dependency_overrides[get_firestore_service] = override_firestore
    app.dependency_overrides[get_auth_service] = override_auth
    app.dependency_overrides[verify_firebase_token] = override_token
    get_settings().admin_api_key = "test-admin-key"
    get_settings().sarvam_api_key = "test-sarvam-key"
    get_settings().reader_qa_daily_limit = 30
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
