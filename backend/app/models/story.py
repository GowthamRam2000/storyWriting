from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, model_validator

from app.models.base import to_camel
from app.models.page import Page


def utc_now() -> datetime:
    return datetime.now(UTC)


GenerationStatus = Literal[
    "pending",
    "generating",
    "qa_review",
    "revision",
    "approved",
    "published",
    "failed",
    "completed",
    "retired",
]


class QaReport(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    agent_name: str
    model: str | None = None
    score: float = Field(..., ge=0.0, le=1.0)
    passed: bool
    feedback: str | None = None
    suggested_revisions: list[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=utc_now)

    def to_firestore(self) -> dict[str, Any]:
        return self.model_dump(exclude_none=True)

    @classmethod
    def from_firestore(cls, data: dict[str, Any]) -> QaReport:
        payload = dict(data)
        if "timestamp" in payload and hasattr(payload["timestamp"], "timestamp"):
            payload["timestamp"] = datetime.fromtimestamp(
                payload["timestamp"].timestamp(), UTC
            )
        return cls.model_validate(payload)


class StoryIndexItem(BaseModel):
    """Just enough of a story to find it by name."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    id: str
    empire_id: str
    title: str
    subtitle: str | None = None
    genre_tags: list[str] = Field(default_factory=list)


class Story(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    id: str = Field(..., description="Unique story id")
    empire_id: str
    title: str
    subtitle: str | None = None
    summary: str = ""
    genre_tags: list[str] = Field(
        default_factory=list,
        validation_alias=AliasChoices("genre_tags", "genreTags", "genre"),
    )
    target_age: int = Field(default=14, ge=8, le=16)
    page_count: int = 0
    estimated_read_time_min: int = 15
    pages: list[Page] = Field(default_factory=list)
    cover_image_url: str | None = None
    reader_qa_starters: list[str] = Field(default_factory=list)
    qa_score: float = 0.0
    qa_reports: list[QaReport] = Field(default_factory=list)
    generation_status: GenerationStatus = "pending"
    revision_count: int = 0
    failure_reason: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    published_at: datetime | None = None

    @model_validator(mode="after")
    def derive_counts(self) -> Story:
        if self.pages:
            self.page_count = len(self.pages)
            # Never trust the stored value: older documents all say 15.
            words = sum(
                page.word_count or len(page.content.split()) for page in self.pages
            )
            self.estimated_read_time_min = max(1, round(words / 220))
        return self

    def to_firestore(self) -> dict[str, Any]:
        self.page_count = len(self.pages)
        dump = self.model_dump(exclude_none=True)
        dump["pages"] = [page.to_firestore() for page in self.pages]
        dump["qa_reports"] = [report.to_firestore() for report in self.qa_reports]
        return dump

    @classmethod
    def from_firestore(cls, doc_id: str, data: dict[str, Any]) -> Story:
        payload = dict(data)
        payload["id"] = doc_id
        if "pages" in payload:
            payload["pages"] = [Page.from_firestore(page) for page in payload["pages"]]
        if "qa_reports" in payload:
            payload["qa_reports"] = [
                QaReport.from_firestore(report) for report in payload["qa_reports"]
            ]
        for ts_field in (
            "created_at",
            "updated_at",
            "published_at",
            "createdAt",
            "updatedAt",
            "publishedAt",
        ):
            if ts_field in payload and hasattr(payload[ts_field], "timestamp"):
                payload[ts_field] = datetime.fromtimestamp(
                    payload[ts_field].timestamp(), UTC
                )
        return cls.model_validate(payload)
