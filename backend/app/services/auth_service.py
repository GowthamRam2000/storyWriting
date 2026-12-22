"""Firebase Auth token verification."""

from __future__ import annotations

import asyncio

import firebase_admin
from firebase_admin import auth

from app.config import Settings, get_settings


class AuthService:
    """Verify Firebase ID tokens."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        # Ensure Firebase is initialized (FirestoreService usually does this first)
        try:
            firebase_admin.get_app()
        except ValueError:
            creds_path = self.settings.firebase_credentials_path
            if creds_path:
                from firebase_admin import credentials

                cred = credentials.Certificate(creds_path)
                firebase_admin.initialize_app(cred)
            else:
                firebase_admin.initialize_app()

    async def verify_token(self, token: str) -> dict[str, object]:
        """Verify a Firebase ID token and return the decoded claims."""
        # Fetches Google's signing certificates when its copy runs out.
        decoded = await asyncio.to_thread(auth.verify_id_token, token)
        return {
            "uid": decoded["uid"],
            "email": decoded.get("email", ""),
            "verified": decoded.get("email_verified", False),
            "claims": decoded,
        }

    async def delete_user(self, uid: str) -> None:
        """Delete the sign-in account. One that is already gone counts as done."""
        try:
            await asyncio.to_thread(auth.delete_user, uid)
        except auth.UserNotFoundError:
            return
