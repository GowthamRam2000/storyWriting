from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from pydantic import BaseModel

from app.dependencies import get_firestore_service
from app.models.story import Story
from app.services.firestore import FirestoreService

router = APIRouter()


class StoryPageResponse(BaseModel):
    story_id: str
    page_number: int
    content: str
    image_url: str | None


@router.get("/stories/{story_id}", response_model=Story)
async def get_story(
    story_id: str,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> Story:
    item = await firestore.get_story(story_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Story not found"
        )
    return item


@router.get("/stories/{story_id}/pages/{page_number}", response_model=StoryPageResponse)
async def get_story_page(
    story_id: str,
    page_number: Annotated[int, Path(ge=1, le=24)],
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> StoryPageResponse:
    item = await firestore.get_story(story_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Story not found"
        )
    if page_number > len(item.pages):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    page = item.pages[page_number - 1]
    return StoryPageResponse(
        story_id=story_id,
        page_number=page.number,
        content=page.content,
        image_url=page.image_url,
    )
