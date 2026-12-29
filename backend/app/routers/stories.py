from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from pydantic import BaseModel

from app.dependencies import get_firestore_service, get_storage_service
from app.models.story import Story, StoryIndexItem
from app.services.firestore import LIVE_STORY_STATUSES, FirestoreService
from app.services.storage import StorageService

router = APIRouter()

TextLanguage = Literal["ta"]
StoryId = Annotated[str, Path(pattern=r"^[A-Za-z0-9_-]{1,120}$")]

PUBLIC_CACHE_HEADER = "public, max-age=120, stale-while-revalidate=600"


class StoryPageResponse(BaseModel):
    story_id: str
    page_number: int
    content: str
    image_url: str | None


class StoryAudioTrack(BaseModel):
    url: str
    duration: float
    # For each page, the second at which each of its paragraphs begins.
    starts: list[list[float]]
    # The words spoken, when they are not the English on the page.
    pages: list[list[str]] | None = None


class StoryAudioResponse(BaseModel):
    tracks: dict[str, StoryAudioTrack]


class StoryTextResponse(BaseModel):
    title: str
    subtitle: str = ""
    # Paragraphs of each page, matching the English one for one.
    pages: list[list[str]]


class StoryTitle(BaseModel):
    title: str
    subtitle: str = ""


class StoryTitlesResponse(BaseModel):
    titles: dict[str, StoryTitle]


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


@router.get("/story-titles/{language}", response_model=StoryTitlesResponse)
async def get_story_titles(
    language: TextLanguage,
    response: Response,
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> StoryTitlesResponse:
    """Every story's title in another language, for shelves and search."""
    titles = await storage.story_text(language, "index")
    response.headers["Cache-Control"] = PUBLIC_CACHE_HEADER
    return StoryTitlesResponse.model_validate({"titles": titles or {}})


@router.get("/stories/{story_id}/text/{language}", response_model=StoryTextResponse)
async def get_story_text(
    story_id: StoryId,
    language: TextLanguage,
    response: Response,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> StoryTextResponse:
    await _live_story(firestore, story_id)
    text = await storage.story_text(language, story_id)
    if text is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Not in this language yet"
        )
    response.headers["Cache-Control"] = PUBLIC_CACHE_HEADER
    return StoryTextResponse.model_validate(text)


@router.get("/stories/{story_id}/audio", response_model=StoryAudioResponse)
async def get_story_audio(
    story_id: StoryId,
    response: Response,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> StoryAudioResponse:
    """The narrations of a story. Empty when it has not been voiced yet."""
    await _live_story(firestore, story_id)
    tracks = await storage.story_audio(story_id)
    response.headers["Cache-Control"] = PUBLIC_CACHE_HEADER
    return StoryAudioResponse.model_validate({"tracks": tracks})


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
