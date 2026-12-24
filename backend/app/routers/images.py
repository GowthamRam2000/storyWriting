from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status

from app.dependencies import get_storage_service
from app.services.storage import StorageService

router = APIRouter()


@router.get("/images/{empire_id}/{story_id}/pages/{page_number}.jpg")
async def get_story_image(
    empire_id: Annotated[str, Path(min_length=1, max_length=80)],
    story_id: Annotated[str, Path(min_length=1, max_length=120)],
    page_number: Annotated[int, Path(ge=1, le=24)],
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> Response:
    blob_name = storage.image_blob_name(empire_id, story_id, page_number)
    try:
        data, content_type = await storage.download_blob(blob_name)
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found",
        ) from None

    return Response(
        content=data,
        media_type=content_type,
        headers={
            "Cache-Control": "public, max-age=604800, stale-while-revalidate=2592000"
        },
    )
