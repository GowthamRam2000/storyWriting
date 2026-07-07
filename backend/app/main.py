from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import (
    admin,
    auth,
    empires,
    health,
    images,
    progress,
    reader_qa,
    stories,
)
from app.utils.logging_config import configure_logging

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging()
    logger.info(
        "app.starting",
        environment=settings.environment,
        debug=settings.debug,
    )
    yield
    logger.info("app.shutting_down")


app = FastAPI(
    title="Indian Empires Story Book",
    description="AI-generated historical fiction stories for ages 12–16.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

settings = get_settings()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(empires.router, prefix="/api/v1", tags=["empires"])
app.include_router(stories.router, prefix="/api/v1", tags=["stories"])
app.include_router(images.router, prefix="/api/v1", tags=["images"])
app.include_router(progress.router, prefix="/api/v1", tags=["progress"])
app.include_router(reader_qa.router, prefix="/api/v1", tags=["reader-qa"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])
