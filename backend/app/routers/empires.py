from __future__ import annotations

import asyncio
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel

from app.dependencies import get_firestore_service
from app.models.empire import Empire
from app.models.story import Story
from app.services.firestore import FirestoreService

router = APIRouter()

PUBLIC_CACHE_HEADER = "public, max-age=60, stale-while-revalidate=300"


# Notes for whoever writes the stories; no page shows them.
WRITERS_NOTES = {
    "period_context",
    "material_culture",
    "settings_menu",
    "sensory_texture",
    "speech_texture",
}


def _to_story_summary(story: Story) -> Story:
    """Return a lightweight shelf-card copy with pages and QA reports stripped.

    Preserves ``page_count``, ``estimated_read_time_min``, and guarantees
    ``cover_image_url`` is populated from the first illustrated page when the
    top-level field is absent (e.g. older published shelves).
    """
    cover = story.cover_image_url
    if not cover:
        for page in story.pages:
            if page.image_url:
                cover = page.image_url
                break
    return story.model_copy(
        update={
            "cover_image_url": cover,
            "page_count": story.page_count or len(story.pages),
            "pages": [],
            "qa_reports": [],
            "reader_qa_starters": [],
        }
    )


class EmpireListResponse(BaseModel):
    items: list[Empire]
    total: int
    limit: int
    offset: int


class EmpireDetailResponse(BaseModel):
    empire: Empire
    stories: list[Story]


@router.get(
    "/empires",
    response_model=EmpireListResponse,
    response_model_exclude={"items": {"__all__": WRITERS_NOTES}},
)
async def list_empires(
    response: Response,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    limit: Annotated[int, Query(ge=1, le=200)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> EmpireListResponse:
    items, total = await firestore.list_empires(limit=limit, offset=offset)
    response.headers["Cache-Control"] = PUBLIC_CACHE_HEADER
    return EmpireListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get(
    "/empires/{empire_id}",
    response_model=EmpireDetailResponse,
    response_model_exclude={"empire": WRITERS_NOTES},
)
async def get_empire(
    empire_id: str,
    response: Response,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    summary: Annotated[bool, Query()] = False,
) -> EmpireDetailResponse:
    item, (stories, _total) = await asyncio.gather(
        firestore.get_empire(empire_id),
        firestore.list_stories_by_empire(empire_id=empire_id, limit=50, offset=0),
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Empire not found"
        )
    if summary:
        stories = [_to_story_summary(story) for story in stories]
    response.headers["Cache-Control"] = PUBLIC_CACHE_HEADER
    return EmpireDetailResponse(empire=item, stories=stories)


class EmpireStoriesResponse(BaseModel):
    items: list[Story]
    total: int
    limit: int
    offset: int


@router.get("/empires/{empire_id}/stories", response_model=EmpireStoriesResponse)
async def get_empire_stories(
    empire_id: str,
    response: Response,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    limit: Annotated[int, Query(ge=1, le=200)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    summary: Annotated[bool, Query()] = False,
) -> EmpireStoriesResponse:
    """Return stories belonging to an empire (paginated)."""
    item, (stories, total) = await asyncio.gather(
        firestore.get_empire(empire_id),
        firestore.list_stories_by_empire(
            empire_id=empire_id, limit=limit, offset=offset
        ),
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Empire not found"
        )
    if summary:
        stories = [_to_story_summary(story) for story in stories]
    response.headers["Cache-Control"] = PUBLIC_CACHE_HEADER
    return EmpireStoriesResponse(
        items=stories,
        total=total,
        limit=limit,
        offset=offset,
    )
