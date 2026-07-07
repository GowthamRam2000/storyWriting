from __future__ import annotations

from typing import Any, Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from app.models.base import to_camel


class Page(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    number: int = Field(..., ge=1, le=24)
    content: str = Field(..., description="Story text for this page")
    word_count: int = 0
    image_url: str | None = None
    image_placement: Literal["full-bleed", "inline"] | None = None
    image_prompt: str | None = None
    image_alt_text: str | None = None
    image_description: str | None = Field(
        default=None,
        validation_alias=AliasChoices(
            "image_description",
            "imageDescription",
            "scene_description",
            "sceneDescription",
        ),
    )

    def to_firestore(self) -> dict[str, Any]:
        return self.model_dump(exclude_none=True)

    @classmethod
    def from_firestore(cls, data: dict[str, Any]) -> Page:
        return cls.model_validate(data)
