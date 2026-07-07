from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from app.dependencies import get_firestore_service
from app.models.empire import Empire
from app.models.story import Story
from app.services.firestore import FirestoreService

router = APIRouter()


class EmpireListResponse(BaseModel):
    items: list[Empire]
    total: int
    limit: int
    offset: int


class EmpireDetailResponse(BaseModel):
    empire: Empire
    stories: list[Story]


@router.get("/empires", response_model=EmpireListResponse)
async def list_empires(
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    limit: Annotated[int, Query(ge=1, le=200)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> EmpireListResponse:
    items, total = await firestore.list_empires(limit=limit, offset=offset)
    return EmpireListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/empires/{empire_id}", response_model=EmpireDetailResponse)
async def get_empire(
    empire_id: str,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> EmpireDetailResponse:
    item = await firestore.get_empire(empire_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Empire not found"
        )
    stories, _total = await firestore.list_stories_by_empire(
        empire_id=empire_id, limit=20, offset=0
    )
    return EmpireDetailResponse(empire=item, stories=stories)


class EmpireStoriesResponse(BaseModel):
    items: list[Story]
    total: int
    limit: int
    offset: int


@router.get("/empires/{empire_id}/stories", response_model=EmpireStoriesResponse)
async def get_empire_stories(
    empire_id: str,
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    limit: Annotated[int, Query(ge=1, le=200)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> EmpireStoriesResponse:
    """Return stories belonging to an empire (paginated)."""
    item = await firestore.get_empire(empire_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Empire not found"
        )
    stories, total = await firestore.list_stories_by_empire(
        empire_id=empire_id, limit=limit, offset=offset
    )
    return EmpireStoriesResponse(
        items=stories,
        total=total,
        limit=limit,
        offset=offset,
    )
