from __future__ import annotations

from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import (
    get_auth_service,
    get_firestore_service,
    verify_firebase_token,
)
from app.services.auth_service import AuthService
from app.services.firestore import FirestoreService

logger = structlog.get_logger()
router = APIRouter()


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    token: Annotated[dict[str, object], Depends(verify_firebase_token)],
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> None:
    """Delete the caller's stored data, then their sign-in account."""
    uid = str(token.get("uid") or "")
    if not uid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
        )
    # Data first: if the second step fails the reader can still sign in and retry.
    removed = await firestore.delete_user_data(uid)
    await auth_service.delete_user(uid)
    logger.info("account.deleted", documents=removed)
