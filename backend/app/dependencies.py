from __future__ import annotations

from typing import Annotated

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer
from firebase_admin import auth as firebase_auth

from app.config import Settings, get_settings
from app.services.auth_service import AuthService
from app.services.firestore import FirestoreService
from app.services.sarvam_client import SarvamClient
from app.services.storage import StorageService

_admin_key_header = APIKeyHeader(name="X-Admin-API-Key", auto_error=False)
bearer_scheme = HTTPBearer(auto_error=False)


async def get_settings_dep() -> Settings:
    return get_settings()


async def get_firestore_service() -> FirestoreService:
    return FirestoreService()


async def get_storage_service() -> StorageService:
    return StorageService()


async def get_auth_service() -> AuthService:
    return AuthService()


async def get_sarvam_client() -> SarvamClient:
    return SarvamClient()


async def verify_firebase_token(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Security(bearer_scheme)
    ],
) -> dict[str, object]:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
        )
    auth_service = AuthService()
    try:
        return await auth_service.verify_token(credentials.credentials)
    except (
        firebase_auth.ExpiredIdTokenError,
        firebase_auth.InvalidIdTokenError,
        firebase_auth.RevokedIdTokenError,
        ValueError,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
        ) from exc
    except firebase_auth.CertificateFetchError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service temporarily unavailable",
        ) from exc


async def verify_admin_key(
    admin_key: Annotated[str | None, Security(_admin_key_header)],
) -> None:
    settings = get_settings()
    if admin_key is None or admin_key != settings.admin_api_key:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden",
        )
