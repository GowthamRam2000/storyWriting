import asyncio
from collections.abc import AsyncIterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import PlainTextResponse

from app.config import get_settings
from app.middleware import RateLimitMiddleware
from app.routers import (
    account,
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


async def _warm_catalog_cache() -> None:
    try:
        from app.services.firestore import FirestoreService

        fs = FirestoreService()
        await fs.list_empires(limit=200, offset=0)
        logger.info("app.cache_warmed")
    except Exception as exc:
        logger.debug("app.cache_warm_skipped", reason=str(exc))


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging()
    logger.info(
        "app.starting",
        environment=settings.environment,
        debug=settings.debug,
    )
    # Database calls wait on the network in threads. One CPU gets only five by
    # default, which made the empire list (a count per empire) queue behind itself.
    asyncio.get_running_loop().set_default_executor(
        ThreadPoolExecutor(max_workers=32, thread_name_prefix="io")
    )
    warm_task: asyncio.Task[None] | None = None
    if settings.environment != "test":
        warm_task = asyncio.create_task(_warm_catalog_cache())
    yield
    if warm_task and not warm_task.done():
        warm_task.cancel()
    logger.info("app.shutting_down")


app = FastAPI(
    title="Indian Empires Story Book",
    description="AI-generated historical fiction stories for readers of all ages.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

settings = get_settings()

# Response compression (70-80% smaller JSON responses)
app.add_middleware(GZipMiddleware, minimum_size=500)

# Added before CORS so a refusal still carries the headers the browser needs.
app.add_middleware(RateLimitMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", include_in_schema=False)
async def root_health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/robots.txt", include_in_schema=False)
async def robots() -> PlainTextResponse:
    # Search engines should index the website, not the raw API.
    return PlainTextResponse("User-agent: *\nDisallow: /\n")


# Routers
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(empires.router, prefix="/api/v1", tags=["empires"])
app.include_router(stories.router, prefix="/api/v1", tags=["stories"])
app.include_router(images.router, prefix="/api/v1", tags=["images"])
app.include_router(progress.router, prefix="/api/v1", tags=["progress"])
app.include_router(reader_qa.router, prefix="/api/v1", tags=["reader-qa"])
app.include_router(account.router, prefix="/api/v1", tags=["account"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])
