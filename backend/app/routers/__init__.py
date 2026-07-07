from __future__ import annotations

from app.routers.admin import router as admin_router
from app.routers.auth import router as auth_router
from app.routers.empires import router as empires_router
from app.routers.health import router as health_router
from app.routers.progress import router as progress_router
from app.routers.stories import router as stories_router

__all__ = [
    "admin_router",
    "auth_router",
    "empires_router",
    "health_router",
    "progress_router",
    "stories_router",
]
