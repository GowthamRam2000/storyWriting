from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from pydantic import BaseModel

from app.dependencies import get_firestore_service
from app.models.story import Story, StoryIndexItem
from app.services.firestore import LIVE_STORY_STATUSES, FirestoreService

router = APIRouter()

PUBLIC_CACHE_HEADER = "public, max-age=120, stale-while-revalidate=600"


class StoryPageResponse(BaseModel):
    story_id: str
    page_number: int
    content: str
    image_url: str | None


class StoryIndexResponse(BaseModel):
    items: list[StoryIndexItem]


async def _live_story(firestore: FirestoreService, story_id: str) -> Story:
    item = await firestore.get_story(story_id)
    # A story taken off its shelf must not stay readable at its old address.
    if item is None or item.generation_status not in LIVE_STORY_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Story not found"
        )
    return item


@router.get("/story-index", response_model=StoryIndexResponse)
async def get_story_index(
    response: Response,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> StoryIndexResponse:
    """Titles and tags of every live story, for the library's search box."""
    items = await firestore.list_story_index()
    response.headers["Cache-Control"] = PUBLIC_CACHE_HEADER
    return StoryIndexResponse(items=items)


@router.get(
    "/stories/{story_id}",
    response_model=Story,
    response_model_exclude={"qa_reports", "failure_reason"},
)
async def get_story(
    story_id: str,
    response: Response,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> Story:
    item = await _live_story(firestore, story_id)
    response.headers["Cache-Control"] = PUBLIC_CACHE_HEADER
    return item


@router.get("/stories/{story_id}/pages/{page_number}", response_model=StoryPageResponse)
async def get_story_page(
    story_id: str,
    page_number: Annotated[int, Path(ge=1, le=24)],
    response: Response,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> StoryPageResponse:
    item = await _live_story(firestore, story_id)
    if page_number > len(item.pages):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    page = item.pages[page_number - 1]
    response.headers["Cache-Control"] = PUBLIC_CACHE_HEADER
    return StoryPageResponse(
        story_id=story_id,
        page_number=page.number,
        content=page.content,
        image_url=page.image_url,
    )
