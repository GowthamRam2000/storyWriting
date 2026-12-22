from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from app.dependencies import get_firestore_service, verify_firebase_token
from app.models.user import MAX_STORY_PAGES, UserNote, UserProgress
from app.services.firestore import FirestoreService

router = APIRouter()


class ProgressGetResponse(BaseModel):
    model_config = ConfigDict(
        alias_generator=lambda value: (
            value.split("_")[0]
            + "".join(part.capitalize() for part in value.split("_")[1:])
        ),
        populate_by_name=True,
    )

    user_id: str
    story_id: str
    last_page_read: int
    is_completed: bool
    bookmarks: list[int]
    notes: list[UserNote]


class ProgressPatchRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    last_page_read: int | None = Field(
        default=None,
        ge=0,
        le=MAX_STORY_PAGES,
        validation_alias=AliasChoices("last_page_read", "lastPageRead", "page"),
    )
    is_completed: bool | None = Field(
        default=None,
        validation_alias=AliasChoices("is_completed", "isCompleted", "completed"),
    )
    bookmarks: (
        list[Annotated[int, Field(ge=0, le=MAX_STORY_PAGES)]] | None
    ) = Field(default=None, max_length=MAX_STORY_PAGES + 1)


@router.get("/me/progress/{story_id}", response_model=ProgressGetResponse)
async def get_progress(
    story_id: str,
    token: Annotated[dict[str, object], Depends(verify_firebase_token)],
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> ProgressGetResponse:
    user_id = str(token.get("uid", ""))
    progress = await firestore.get_progress(user_id, story_id)
    if progress is None:
        progress = UserProgress(user_id=user_id, story_id=story_id)
    return ProgressGetResponse(
        user_id=progress.user_id,
        story_id=progress.story_id,
        last_page_read=progress.last_page_read,
        is_completed=progress.is_completed,
        bookmarks=progress.bookmarks,
        notes=progress.notes,
    )


class ProgressPostRequest(ProgressPatchRequest):
    story_id: str = Field(
        min_length=1,
        max_length=160,
        pattern=r"^[\w-]+$",
        validation_alias=AliasChoices("story_id", "storyId"),
    )


@router.patch("/me/progress/{story_id}", response_model=ProgressGetResponse)
async def patch_progress(
    story_id: str,
    body: ProgressPatchRequest,
    token: Annotated[dict[str, object], Depends(verify_firebase_token)],
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> ProgressGetResponse:
    user_id = str(token.get("uid", ""))
    progress = await firestore.get_progress(user_id, story_id)
    if progress is None:
        progress = UserProgress(user_id=user_id, story_id=story_id)
    if body.last_page_read is not None:
        progress.last_page_read = body.last_page_read
    if body.is_completed is not None:
        progress.is_completed = body.is_completed
    if body.bookmarks is not None:
        progress.bookmarks = body.bookmarks
    await firestore.save_progress(progress)
    return ProgressGetResponse(
        user_id=progress.user_id,
        story_id=progress.story_id,
        last_page_read=progress.last_page_read,
        is_completed=progress.is_completed,
        bookmarks=progress.bookmarks,
        notes=progress.notes,
    )


@router.post("/me/progress", response_model=ProgressGetResponse)
async def post_progress(
    body: ProgressPostRequest,
    token: Annotated[dict[str, object], Depends(verify_firebase_token)],
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> ProgressGetResponse:
    return await patch_progress(body.story_id, body, token, firestore)
