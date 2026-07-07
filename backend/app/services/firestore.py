"""Firestore-backed storage for empires, stories, and user progress."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import firebase_admin
from firebase_admin import credentials, firestore
from firebase_admin.firestore import client as firestore_client
from google.cloud.firestore_v1 import FieldFilter, Increment

from app.config import Settings, get_settings
from app.models.empire import Empire
from app.models.story import Story
from app.models.user import UserProgress


class FirestoreService:
    """Async Firestore service with pagination support."""

    _db: firestore_client.Client | None = None

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        if FirestoreService._db is None:
            self._init_firebase()

    def _init_firebase(self) -> None:
        try:
            app = firebase_admin.get_app()
        except ValueError:
            creds_path = self.settings.firebase_credentials_path
            options = (
                {"projectId": self.settings.firebase_project_id}
                if self.settings.firebase_project_id
                else None
            )
            if creds_path:
                cred = credentials.Certificate(creds_path)
                app = firebase_admin.initialize_app(cred, options)
            else:
                app = firebase_admin.initialize_app(options=options)
        FirestoreService._db = firestore.client(
            app=app, database_id=self.settings.firestore_database
        )

    @property
    def db(self) -> firestore_client.Client:
        if FirestoreService._db is None:
            self._init_firebase()
        return FirestoreService._db

    # ------------------------------------------------------------------
    # Empires
    # ------------------------------------------------------------------
    async def create_empire(self, empire: Empire) -> None:
        self.db.collection("empires").document(empire.id).set(empire.to_firestore())

    async def upsert_empire_content(self, empire: Empire) -> None:
        """Merge fact-sheet content into an empire doc.

        Unlike create_empire's full overwrite, existing docs keep their live
        counters, cover image, and palette.
        """
        doc_ref = self.db.collection("empires").document(empire.id)
        payload = empire.to_firestore()
        if doc_ref.get().exists:
            for protected in (
                "published_story_count",
                "cover_image_url",
                "color_palette",
                "created_at",
            ):
                payload.pop(protected, None)
        doc_ref.set(payload, merge=True)

    async def get_empire(self, empire_id: str) -> Empire | None:
        doc = self.db.collection("empires").document(empire_id).get()
        if not doc.exists:
            return None
        item = Empire.from_firestore(doc.id, doc.to_dict() or {})
        self._hydrate_live_story_count(item)
        return item

    async def list_empires(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[Empire], int]:
        """Return paginated empires + total count."""
        total = self._count_collection("empires")
        docs = (
            self.db.collection("empires")
            .order_by("name")
            .offset(offset)
            .limit(limit)
            .stream()
        )
        items: list[Empire] = []
        for doc in docs:
            item = Empire.from_firestore(doc.id, doc.to_dict() or {})
            if item.published_story_count > item.story_count:
                item.story_count = item.published_story_count
            items.append(item)
        return items, total

    def _count_collection(self, collection_name: str) -> int:
        query = self.db.collection(collection_name)
        try:
            count_result = query.count().get()
            if count_result and count_result[0]:
                return int(count_result[0][0].value)
        except Exception:
            return len(list(query.stream()))
        return 0

    def _hydrate_live_story_count(self, empire: Empire) -> None:
        """Derive live story count from the stories collection.

        The UI should reflect actual published content even if the denormalized
        counter was missed by an older generation job.
        """
        count = self._count_stories_by_empire(empire.id)
        empire.published_story_count = count
        if count > empire.story_count:
            empire.story_count = count

    def _count_stories_by_empire(self, empire_id: str) -> int:
        query = self.db.collection("stories").where(
            filter=FieldFilter("empire_id", "==", empire_id)
        )
        try:
            count_result = query.count().get()
            if count_result and count_result[0]:
                return int(count_result[0][0].value)
        except Exception:
            return len(list(query.stream()))
        return 0

    async def update_empire(self, empire_id: str, data: dict[str, Any]) -> None:
        self.db.collection("empires").document(empire_id).update(data)

    # ------------------------------------------------------------------
    # Stories
    # ------------------------------------------------------------------
    async def create_story(self, story: Story) -> None:
        self.db.collection("stories").document(story.id).set(story.to_firestore())

    async def get_story(self, story_id: str) -> Story | None:
        doc = self.db.collection("stories").document(story_id).get()
        if not doc.exists:
            return None
        return Story.from_firestore(doc.id, doc.to_dict() or {})

    async def list_stories_by_empire(
        self,
        empire_id: str,
        target_age: int | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Story], int]:
        query = self.db.collection("stories").where(
            filter=FieldFilter("empire_id", "==", empire_id)
        )
        if target_age is not None:
            query = query.where(filter=FieldFilter("target_age", "==", target_age))

        # Use Firestore aggregation count (fast, server-side)
        count_agg = query.count()
        count_result = count_agg.get()
        total = int(count_result[0][0].value) if count_result and count_result[0] else 0

        try:
            docs = query.order_by("title").offset(offset).limit(limit).stream()
            items = [Story.from_firestore(d.id, d.to_dict() or {}) for d in docs]
        except Exception:
            # Fallback: stream all and slice locally if ordering fails
            total_docs = list(query.stream())
            items = [Story.from_firestore(d.id, d.to_dict() or {}) for d in total_docs]
            items = sorted(items, key=lambda item: item.title)[offset : offset + limit]
        return items, total

    async def update_story(self, story_id: str, data: dict[str, Any]) -> None:
        self.db.collection("stories").document(story_id).update(data)

    async def delete_story(self, story_id: str) -> None:
        self.db.collection("stories").document(story_id).delete()

    async def create_failed_story(self, story: Story) -> None:
        self.db.collection("failedStories").document(story.id).set(story.to_firestore())

    async def create_story_memory(
        self,
        story_id: str,
        memory: dict[str, Any],
    ) -> None:
        """Store compact story-memory metadata for future uniqueness checks."""
        payload = dict(memory)
        payload["story_id"] = story_id
        payload["updated_at"] = firestore.SERVER_TIMESTAMP
        payload.setdefault("created_at", firestore.SERVER_TIMESTAMP)
        self.db.collection("storyMemories").document(story_id).set(payload, merge=True)

    async def list_story_memories_by_empire(
        self,
        empire_id: str,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Return compact memory rows for one empire without requiring a composite index."""
        if limit <= 0:
            return []
        docs = (
            self.db.collection("storyMemories")
            .where(filter=FieldFilter("empire_id", "==", empire_id))
            .limit(limit)
            .stream()
        )
        rows: list[dict[str, Any]] = []
        for doc in docs:
            data = doc.to_dict() or {}
            data["id"] = doc.id
            rows.append(data)
        return rows

    async def list_story_memories(
        self,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Return a global sample of story memories for cross-empire uniqueness."""
        if limit <= 0:
            return []
        docs = self.db.collection("storyMemories").limit(limit).stream()
        rows: list[dict[str, Any]] = []
        for doc in docs:
            data = doc.to_dict() or {}
            data["id"] = doc.id
            rows.append(data)
        return rows

    async def increment_published_story_count(self, empire_id: str) -> None:
        self.db.collection("empires").document(empire_id).update(
            {
                "published_story_count": Increment(1),
                "updated_at": firestore.SERVER_TIMESTAMP,
            }
        )

    async def create_generation_job(self, job_id: str, data: dict[str, Any]) -> None:
        self.db.collection("generationJobs").document(job_id).set(data)

    async def update_generation_job(self, job_id: str, data: dict[str, Any]) -> None:
        self.db.collection("generationJobs").document(job_id).set(data, merge=True)

    async def get_generation_job(self, job_id: str) -> dict[str, Any] | None:
        doc = self.db.collection("generationJobs").document(job_id).get()
        return doc.to_dict() if doc.exists else None

    # ------------------------------------------------------------------
    # Progress
    # ------------------------------------------------------------------
    async def get_progress(self, user_id: str, story_id: str) -> UserProgress | None:
        doc_id = f"{user_id}:{story_id}"
        doc = self.db.collection("progress").document(doc_id).get()
        if not doc.exists:
            return None
        return UserProgress.from_firestore(doc.to_dict() or {})

    async def save_progress(self, progress: UserProgress) -> None:
        doc_id = f"{progress.user_id}:{progress.story_id}"
        self.db.collection("progress").document(doc_id).set(progress.to_firestore())

    async def list_progress_by_user(
        self, user_id: str, limit: int = 100
    ) -> list[UserProgress]:
        docs = (
            self.db.collection("progress")
            .where("user_id", "==", user_id)
            .order_by("updated_at", direction=firestore.Query.DESCENDING)
            .limit(limit)
            .stream()
        )
        return [UserProgress.from_firestore(d.to_dict()) for d in docs]

    # ------------------------------------------------------------------
    # Reader Q&A quota
    # ------------------------------------------------------------------
    async def consume_reader_qa_quota(
        self,
        user_id: str,
        *,
        daily_limit: int = 30,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        """Reserve one Q&A question for a user for the UTC day."""
        usage_date = (now or datetime.now(UTC)).date().isoformat()
        doc_ref = self.db.collection("readerQaUsage").document(
            f"{user_id}:{usage_date}"
        )
        transaction = self.db.transaction()

        @firestore.transactional
        def update_in_transaction(transaction: Any) -> dict[str, Any]:
            snapshot = doc_ref.get(transaction=transaction)
            data = snapshot.to_dict() if snapshot.exists else {}
            count = int(data.get("count", 0) or 0)
            if count >= daily_limit:
                return {
                    "allowed": False,
                    "count": count,
                    "limit": daily_limit,
                    "remaining": 0,
                    "date": usage_date,
                }

            next_count = count + 1
            payload = {
                "user_id": user_id,
                "date": usage_date,
                "count": next_count,
                "limit": daily_limit,
                "updated_at": firestore.SERVER_TIMESTAMP,
            }
            if not snapshot.exists:
                payload["created_at"] = firestore.SERVER_TIMESTAMP
            transaction.set(doc_ref, payload, merge=True)
            return {
                "allowed": True,
                "count": next_count,
                "limit": daily_limit,
                "remaining": max(0, daily_limit - next_count),
                "date": usage_date,
            }

        return update_in_transaction(transaction)

    async def refund_reader_qa_quota(
        self,
        user_id: str,
        *,
        now: datetime | None = None,
    ) -> None:
        """Refund one reserved Q&A question after a model/service failure."""
        usage_date = (now or datetime.now(UTC)).date().isoformat()
        doc_ref = self.db.collection("readerQaUsage").document(
            f"{user_id}:{usage_date}"
        )
        transaction = self.db.transaction()

        @firestore.transactional
        def update_in_transaction(transaction: Any) -> None:
            snapshot = doc_ref.get(transaction=transaction)
            if not snapshot.exists:
                return
            data = snapshot.to_dict() or {}
            count = max(0, int(data.get("count", 0) or 0) - 1)
            transaction.set(
                doc_ref,
                {
                    "count": count,
                    "updated_at": firestore.SERVER_TIMESTAMP,
                },
                merge=True,
            )

        update_in_transaction(transaction)
