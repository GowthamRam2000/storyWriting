"""Firestore-backed storage for empires, stories, and user progress."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any

import firebase_admin
from firebase_admin import credentials, firestore
from firebase_admin.firestore import client as firestore_client
from google.cloud.firestore_v1 import FieldFilter, Increment

from app.config import Settings, get_settings
from app.models.empire import Empire
from app.models.story import Story, StoryIndexItem
from app.models.user import UserProgress

LIVE_STORY_STATUSES = {"published", "completed"}
# Counts every reader's questions together. Firebase uids are longer, so it cannot clash.
READER_QA_SITE_USAGE_ID = "site"
STORY_INDEX_CACHE_KEY = "story-index"
# The index reads every story once, so it is kept longer than the shelves.
STORY_INDEX_TTL_SEC = 1800.0


def _is_live_story_data(data: dict[str, Any]) -> bool:
    status = str(
        data.get("generation_status") or data.get("generationStatus") or ""
    ).strip()
    return status in LIVE_STORY_STATUSES


class FirestoreService:
    """Async Firestore service with pagination and short-TTL read caching."""

    _db: firestore_client.Client | None = None
    _read_cache: dict[str, tuple[float, Any]] = {}
    _cache_ttl_sec: float = 300.0
    _loading: dict[str, asyncio.Task[Any]] = {}

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        if FirestoreService._db is None:
            self._init_firebase()

    @classmethod
    def _cache_get(cls, key: str) -> Any | None:
        entry = cls._read_cache.get(key)
        if entry is None:
            return None
        expires_at, value = entry
        if time.monotonic() >= expires_at:
            cls._read_cache.pop(key, None)
            return None
        return value

    @classmethod
    def _cache_set(cls, key: str, value: Any, ttl_sec: float | None = None) -> None:
        ttl = cls._cache_ttl_sec if ttl_sec is None else ttl_sec
        cls._read_cache[key] = (time.monotonic() + ttl, value)

    @classmethod
    async def _load_once(cls, key: str, load: Callable[[], Awaitable[Any]]) -> Any:
        """Run `load` once for readers who miss the cache at the same moment."""
        task = cls._loading.get(key)
        if task is None or task.done():
            task = asyncio.ensure_future(load())
            cls._loading[key] = task

            def forget(finished: asyncio.Task[Any]) -> None:
                if cls._loading.get(key) is finished:
                    del cls._loading[key]

            task.add_done_callback(forget)
        # Shielded: one reader leaving must not cancel the load for the others.
        return await asyncio.shield(task)

    @classmethod
    def invalidate_cache(
        cls, *, empire_id: str | None = None, story_id: str | None = None
    ) -> None:
        if empire_id is None and story_id is None:
            cls._read_cache.clear()
            return
        to_delete = [
            key
            for key in cls._read_cache
            if key.startswith("empires:list:")
            or key == STORY_INDEX_CACHE_KEY
            or (
                empire_id
                and (
                    key == f"empire:{empire_id}"
                    or key.startswith(f"stories:{empire_id}:")
                )
            )
            or (story_id and key == f"story:{story_id}")
        ]
        for key in to_delete:
            cls._read_cache.pop(key, None)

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
        await asyncio.to_thread(
            self.db.collection("empires").document(empire.id).set, empire.to_firestore()
        )
        self.invalidate_cache(empire_id=empire.id)

    async def upsert_empire_content(self, empire: Empire) -> None:
        """Merge fact-sheet content into an empire doc.

        Unlike create_empire's full overwrite, existing docs keep their live
        counters, cover image, and palette.
        """
        doc_ref = self.db.collection("empires").document(empire.id)
        payload = empire.to_firestore()

        def _write() -> None:
            if doc_ref.get().exists:
                for protected in (
                    "published_story_count",
                    "cover_image_url",
                    "color_palette",
                    "created_at",
                ):
                    payload.pop(protected, None)
            doc_ref.set(payload, merge=True)

        await asyncio.to_thread(_write)
        self.invalidate_cache(empire_id=empire.id)

    async def get_empire(self, empire_id: str) -> Empire | None:
        cache_key = f"empire:{empire_id}"
        cached = self._cache_get(cache_key)
        if cached is not None:
            return cached

        def _fetch_doc():
            return self.db.collection("empires").document(empire_id).get()

        doc, count = await asyncio.gather(
            asyncio.to_thread(_fetch_doc),
            asyncio.to_thread(self._count_stories_by_empire, empire_id),
        )
        if not doc.exists:
            return None
        item = Empire.from_firestore(doc.id, doc.to_dict() or {})
        self._apply_live_story_count(item, count)
        self._cache_set(cache_key, item)
        return item

    async def list_empires(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[Empire], int]:
        """Return paginated empires + total count."""
        cache_key = f"empires:list:{limit}:{offset}"
        cached = self._cache_get(cache_key)
        if cached is not None:
            return cached
        return await self._load_once(
            cache_key, lambda: self._load_empires(cache_key, limit, offset)
        )

    async def _load_empires(
        self, cache_key: str, limit: int, offset: int
    ) -> tuple[list[Empire], int]:
        def _fetch_page() -> list[Empire]:
            docs = (
                self.db.collection("empires")
                .order_by("name")
                .offset(offset)
                .limit(limit)
                .stream()
            )
            return [Empire.from_firestore(doc.id, doc.to_dict() or {}) for doc in docs]

        items = await asyncio.to_thread(_fetch_page)
        # Total and live-story counts are independent queries; hydrating them
        # sequentially on the event loop was the 10-20s /empires bottleneck.
        total, *counts = await asyncio.gather(
            asyncio.to_thread(self._count_collection, "empires"),
            *(
                asyncio.to_thread(self._count_stories_by_empire, item.id)
                for item in items
            ),
        )
        for item, count in zip(items, counts, strict=True):
            self._apply_live_story_count(item, count)
            self._cache_set(f"empire:{item.id}", item)
        result = (items, total)
        self._cache_set(cache_key, result)
        return result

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
        self._apply_live_story_count(empire, self._count_stories_by_empire(empire.id))

    @staticmethod
    def _apply_live_story_count(empire: Empire, count: int) -> None:
        empire.published_story_count = count
        if count > empire.story_count:
            empire.story_count = count

    def _count_stories_by_empire(self, empire_id: str) -> int:
        query = self.db.collection("stories").where(
            filter=FieldFilter("empire_id", "==", empire_id)
        )
        try:
            # Server-side aggregate: equality-only filters, so Firestore serves
            # it by merging single-field indexes — no composite index needed.
            result = (
                query.where(
                    filter=FieldFilter(
                        "generation_status", "in", sorted(LIVE_STORY_STATUSES)
                    )
                )
                .count()
                .get()
            )
            if result and result[0]:
                return int(result[0][0].value)
            return 0
        except Exception:
            # Fallback keeps the exact legacy predicate (both field spellings)
            # while projecting away page content so we never stream whole books.
            docs = query.select(["generation_status", "generationStatus"]).stream()
            return sum(1 for doc in docs if _is_live_story_data(doc.to_dict() or {}))

    async def count_live_stories_by_empire(self, empire_id: str) -> int:
        return self._count_stories_by_empire(empire_id)

    async def update_empire(self, empire_id: str, data: dict[str, Any]) -> None:
        await asyncio.to_thread(
            self.db.collection("empires").document(empire_id).update, data
        )
        self.invalidate_cache(empire_id=empire_id)

    # ------------------------------------------------------------------
    # Stories
    # ------------------------------------------------------------------
    async def create_story(self, story: Story) -> None:
        await asyncio.to_thread(
            self.db.collection("stories").document(story.id).set, story.to_firestore()
        )
        self.invalidate_cache(empire_id=story.empire_id, story_id=story.id)

    async def get_story(self, story_id: str) -> Story | None:
        cache_key = f"story:{story_id}"
        cached = self._cache_get(cache_key)
        if cached is not None:
            return cached

        async def _load() -> Story | None:
            doc = await asyncio.to_thread(
                self.db.collection("stories").document(story_id).get
            )
            if not doc.exists:
                return None
            story = Story.from_firestore(doc.id, doc.to_dict() or {})
            self._cache_set(cache_key, story)
            return story

        return await self._load_once(cache_key, _load)

    async def list_story_index(self) -> list[StoryIndexItem]:
        """Every live story's title and tags, without its pages, for searching."""
        cached = self._cache_get(STORY_INDEX_CACHE_KEY)
        if cached is not None:
            return cached

        def _fetch() -> list[StoryIndexItem]:
            docs = (
                self.db.collection("stories")
                .where(
                    filter=FieldFilter(
                        "generation_status", "in", sorted(LIVE_STORY_STATUSES)
                    )
                )
                .select(["empire_id", "title", "subtitle", "genre_tags"])
                .stream()
            )
            items = []
            for doc in docs:
                data = doc.to_dict() or {}
                if data.get("empire_id") and data.get("title"):
                    items.append(StoryIndexItem(id=doc.id, **data))
            return sorted(items, key=lambda item: item.title)

        async def _load() -> list[StoryIndexItem]:
            items = await asyncio.to_thread(_fetch)
            self._cache_set(STORY_INDEX_CACHE_KEY, items, STORY_INDEX_TTL_SEC)
            return items

        return await self._load_once(STORY_INDEX_CACHE_KEY, _load)

    async def list_stories_by_empire(
        self,
        empire_id: str,
        target_age: int | None = None,
        limit: int = 50,
        offset: int = 0,
        include_retired: bool = False,
    ) -> tuple[list[Story], int]:
        cache_key = f"stories:{empire_id}:{target_age}:{int(include_retired)}"
        cached_all = self._cache_get(cache_key)
        if cached_all is not None:
            return cached_all[offset : offset + limit], len(cached_all)

        def _fetch_all() -> list[Story]:
            query = self.db.collection("stories").where(
                filter=FieldFilter("empire_id", "==", empire_id)
            )
            if target_age is not None:
                query = query.where(filter=FieldFilter("target_age", "==", target_age))
            if not include_retired:
                query = query.where(
                    filter=FieldFilter(
                        "generation_status", "in", sorted(LIVE_STORY_STATUSES)
                    )
                )
            docs = list(query.stream())
            stories = [Story.from_firestore(d.id, d.to_dict() or {}) for d in docs]
            if not include_retired:
                stories = [
                    item
                    for item in stories
                    if item.generation_status in LIVE_STORY_STATUSES
                ]
            stories.sort(key=lambda item: item.title)
            return stories

        async def _load() -> list[Story]:
            stories = await asyncio.to_thread(_fetch_all)
            self._cache_set(cache_key, stories)
            for item in stories:
                self._cache_set(f"story:{item.id}", item)
            return stories

        all_items = await self._load_once(cache_key, _load)
        return all_items[offset : offset + limit], len(all_items)

    async def update_story(self, story_id: str, data: dict[str, Any]) -> None:
        await asyncio.to_thread(
            self.db.collection("stories").document(story_id).update, data
        )
        self.invalidate_cache(empire_id=data.get("empire_id"), story_id=story_id)
        if not data.get("empire_id"):
            # Clear empire story list caches conservatively when empire_id isn't in patch
            self.invalidate_cache()

    async def delete_story(self, story_id: str) -> None:
        await asyncio.to_thread(self.db.collection("stories").document(story_id).delete)
        self.invalidate_cache()

    async def increment_published_story_count(self, empire_id: str) -> None:
        await asyncio.to_thread(
            self.db.collection("empires").document(empire_id).update,
            {
                "published_story_count": Increment(1),
                "updated_at": firestore.SERVER_TIMESTAMP,
            },
        )
        self.invalidate_cache(empire_id=empire_id)

    # ------------------------------------------------------------------
    # Progress
    # ------------------------------------------------------------------
    async def get_progress(self, user_id: str, story_id: str) -> UserProgress | None:
        doc_id = f"{user_id}:{story_id}"
        doc = await asyncio.to_thread(
            self.db.collection("progress").document(doc_id).get
        )
        if not doc.exists:
            return None
        return UserProgress.from_firestore(doc.to_dict() or {})

    async def save_progress(self, progress: UserProgress) -> None:
        doc_id = f"{progress.user_id}:{progress.story_id}"
        await asyncio.to_thread(
            self.db.collection("progress").document(doc_id).set,
            progress.to_firestore(),
        )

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
        site_daily_limit: int = 1000,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        """Reserve one Q&A question for a user, and for the site, for the UTC day."""
        usage_date = (now or datetime.now(UTC)).date().isoformat()
        usage = self.db.collection("readerQaUsage")
        doc_ref = usage.document(f"{user_id}:{usage_date}")
        site_ref = usage.document(f"{READER_QA_SITE_USAGE_ID}:{usage_date}")
        transaction = self.db.transaction()

        @firestore.transactional
        def update_in_transaction(transaction: Any) -> dict[str, Any]:
            snapshot = doc_ref.get(transaction=transaction)
            site_snapshot = site_ref.get(transaction=transaction)
            data = (snapshot.to_dict() or {}) if snapshot.exists else {}
            site_data = (site_snapshot.to_dict() or {}) if site_snapshot.exists else {}
            count = int(data.get("count", 0) or 0)
            site_count = int(site_data.get("count", 0) or 0)
            site_full = site_count >= site_daily_limit
            if count >= daily_limit or site_full:
                return {
                    "allowed": False,
                    "site_full": site_full and count < daily_limit,
                    "count": count,
                    "limit": daily_limit,
                    "remaining": max(0, daily_limit - count),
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
            transaction.set(
                site_ref,
                {
                    "date": usage_date,
                    "count": site_count + 1,
                    "limit": site_daily_limit,
                    "updated_at": firestore.SERVER_TIMESTAMP,
                },
                merge=True,
            )
            return {
                "allowed": True,
                "count": next_count,
                "limit": daily_limit,
                "remaining": max(0, daily_limit - next_count),
                "date": usage_date,
            }

        return update_in_transaction(transaction)

    # ------------------------------------------------------------------
    # Reader Q&A threads
    # ------------------------------------------------------------------
    @staticmethod
    def reader_qa_thread_id(user_id: str, story_id: str) -> str:
        return f"{user_id}__{story_id}"

    async def get_reader_qa_thread(
        self,
        user_id: str,
        story_id: str,
    ) -> dict[str, Any] | None:
        """Return the stored Q&A thread for one user + story, if any."""
        doc_id = self.reader_qa_thread_id(user_id, story_id)
        doc = await asyncio.to_thread(
            self.db.collection("readerQaThreads").document(doc_id).get
        )
        if not doc.exists:
            return None
        return doc.to_dict() or {}

    async def append_reader_qa_turns(
        self,
        user_id: str,
        story_id: str,
        turns: list[dict[str, Any]],
        *,
        summary: str | None = None,
        max_messages: int = 20,
    ) -> dict[str, Any]:
        """Append conversation turns, trimming to the newest max_messages."""
        doc_id = self.reader_qa_thread_id(user_id, story_id)
        doc_ref = self.db.collection("readerQaThreads").document(doc_id)

        def _write() -> dict[str, Any]:
            snapshot = doc_ref.get()
            data = (snapshot.to_dict() or {}) if snapshot.exists else {}
            messages = list(data.get("messages") or [])
            messages.extend(turns)
            if max_messages > 0:
                messages = messages[-max_messages:]
            payload: dict[str, Any] = {
                "user_id": user_id,
                "story_id": story_id,
                "messages": messages,
                "summary": summary if summary is not None else data.get("summary"),
                "updated_at": firestore.SERVER_TIMESTAMP,
            }
            doc_ref.set(payload, merge=True)
            return payload

        return await asyncio.to_thread(_write)

    async def get_reader_qa_page_starters(self, doc_id: str) -> dict[str, Any] | None:
        """Return cached page-level starter questions, if generated before."""
        doc = await asyncio.to_thread(
            self.db.collection("readerQaPageStarters").document(doc_id).get
        )
        if not doc.exists:
            return None
        return doc.to_dict() or {}

    async def set_reader_qa_page_starters(
        self, doc_id: str, payload: dict[str, Any]
    ) -> None:
        data = {**payload, "updated_at": firestore.SERVER_TIMESTAMP}
        await asyncio.to_thread(
            self.db.collection("readerQaPageStarters").document(doc_id).set, data
        )

    async def refund_reader_qa_quota(
        self,
        user_id: str,
        *,
        now: datetime | None = None,
    ) -> None:
        """Refund one reserved Q&A question after a model/service failure."""
        usage_date = (now or datetime.now(UTC)).date().isoformat()
        usage = self.db.collection("readerQaUsage")
        refs = [
            usage.document(f"{user_id}:{usage_date}"),
            usage.document(f"{READER_QA_SITE_USAGE_ID}:{usage_date}"),
        ]
        transaction = self.db.transaction()

        @firestore.transactional
        def update_in_transaction(transaction: Any) -> None:
            # Firestore wants every read in a transaction before its first write.
            snapshots = [ref.get(transaction=transaction) for ref in refs]
            for ref, snapshot in zip(refs, snapshots, strict=True):
                if not snapshot.exists:
                    continue
                data = snapshot.to_dict() or {}
                transaction.set(
                    ref,
                    {
                        "count": max(0, int(data.get("count", 0) or 0) - 1),
                        "updated_at": firestore.SERVER_TIMESTAMP,
                    },
                    merge=True,
                )

        update_in_transaction(transaction)

    async def delete_reader_qa_thread(self, user_id: str, story_id: str) -> None:
        doc_id = self.reader_qa_thread_id(user_id, story_id)
        await asyncio.to_thread(
            self.db.collection("readerQaThreads").document(doc_id).delete
        )

    # ------------------------------------------------------------------
    # Accounts
    # ------------------------------------------------------------------
    async def get_user_profile(self, user_id: str) -> dict[str, Any] | None:
        """Return the age and consent record the reader saved for themselves."""
        doc = await asyncio.to_thread(self.db.collection("users").document(user_id).get)
        return (doc.to_dict() or {}) if doc.exists else None

    async def delete_user_data(self, user_id: str) -> int:
        """Delete everything stored about one reader. Returns documents removed."""

        def _delete() -> int:
            refs = {}
            for collection in ("progress", "readerQaThreads", "readerQaUsage"):
                query = self.db.collection(collection).where(
                    filter=FieldFilter("user_id", "==", user_id)
                )
                for doc in query.stream():
                    refs[doc.reference.path] = doc.reference
            # Last, so a failure part-way leaves the profile and can be retried.
            for collection in ("bookmarks", "progress", "users"):
                ref = self.db.collection(collection).document(user_id)
                refs[ref.path] = ref
            for ref in refs.values():
                ref.delete()
            return len(refs)

        return await asyncio.to_thread(_delete)
