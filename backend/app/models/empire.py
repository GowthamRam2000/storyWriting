from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator

from app.models.base import to_camel


def utc_now() -> datetime:
    return datetime.now(UTC)


class Empire(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    id: str = Field(..., description="Unique slug, e.g. 'chola-empire'")
    slug: str | None = None
    name: str
    name_native: str | None = Field(
        default=None,
        validation_alias=AliasChoices(
            "name_native", "nameNative", "name_tamil", "nameTamil"
        ),
    )
    time_period: str
    region: str
    capital: list[str] = Field(default_factory=list)
    overview: str = Field(..., description="2-3 paragraph summary for ages 12+")
    period_context: str | None = None
    material_culture: str | None = None
    settings_menu: list[str] = Field(default_factory=list)
    sensory_texture: str | None = None
    speech_texture: str | None = None
    story_count: int = 20
    published_story_count: int = 0
    cover_image_url: str | None = None
    color_palette: dict[str, str] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    @field_validator("capital", mode="before")
    @classmethod
    def split_capital(cls, value: object) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return [str(value)]

    def to_firestore(self) -> dict[str, Any]:
        dump = self.model_dump(exclude_none=True)
        dump["slug"] = dump.get("slug") or self.id
        return dump

    @classmethod
    def from_firestore(cls, doc_id: str, data: dict[str, Any]) -> Empire:
        payload = dict(data)
        payload["id"] = doc_id
        for ts_field in ("created_at", "updated_at", "createdAt", "updatedAt"):
            if ts_field in payload and hasattr(payload[ts_field], "timestamp"):
                payload[ts_field] = datetime.fromtimestamp(
                    payload[ts_field].timestamp(), UTC
                )
        return cls.model_validate(payload)
