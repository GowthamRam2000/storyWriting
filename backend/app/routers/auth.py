from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from app.dependencies import get_auth_service
from app.services.auth_service import AuthService

router = APIRouter()


class VerifyTokenRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id_token: str = Field(validation_alias=AliasChoices("id_token", "idToken", "token"))


class VerifyTokenResponse(BaseModel):
    uid: str
    email: str | None
    verified: bool


@router.post("/auth/verify", response_model=VerifyTokenResponse)
async def verify_token(
    body: VerifyTokenRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> VerifyTokenResponse:
    result = await auth_service.verify_token(body.id_token)
    if not result.get("verified", False):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )
    return VerifyTokenResponse(
        uid=str(result.get("uid", "")),
        email=str(result.get("email")) if result.get("email") else None,
        verified=True,
    )
