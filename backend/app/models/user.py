from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.base import to_camel

# Matches the page limit of the public story routes.
MAX_STORY_PAGES = 24


def utc_now() -> datetime:
    return datetime.now(UTC)


class UserNote(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    page_number: int
    text: str
    created_at: datetime = Field(default_factory=utc_now)


class UserProgress(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    user_id: str
    story_id: str
    last_page_read: int = Field(default=0, ge=0, le=MAX_STORY_PAGES)
    is_completed: bool = False
    bookmarks: list[int] = Field(default_factory=list)
    notes: list[UserNote] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=utc_now)

    def to_firestore(self) -> dict[str, Any]:
        return self.model_dump(exclude_none=True)

    @classmethod
    def from_firestore(cls, data: dict[str, Any]) -> UserProgress:
        payload = dict(data)
        if "updated_at" in payload and hasattr(payload["updated_at"], "timestamp"):
            payload["updated_at"] = datetime.fromtimestamp(
                payload["updated_at"].timestamp(), UTC
            )
        return cls.model_validate(payload)
