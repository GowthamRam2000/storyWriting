"""Per-visitor request limits for the public API."""

from __future__ import annotations

import ipaddress
import re
import time
from collections import OrderedDict

from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.config import get_settings

_STORY_PATH = re.compile(
    r"^/api/v1/stories/([^/]+)(/pages/\d+|/audio|/text/[a-z]+)?/?$"
)
_FULL_LIST_PATH = re.compile(r"^/api/v1/empires/[^/]+(/stories)?/?$")
# Covers and page art reach us through the website's image optimiser, so every
# reader's pictures arrive from one address and cannot be counted per visitor.
_UNCOUNTED = re.compile(r"^(/health|/robots\.txt|/api/v1/(health|images)(/|$))")
# A listing without ?summary=true carries whole stories, so it costs like many.
_FULL_LIST_COST = 50
_MAX_TRACKED = 20_000

_windows: OrderedDict[tuple[str, str], tuple[float, int, set[int]]] = OrderedDict()


def reset_rate_limits() -> None:
    _windows.clear()


def client_key(request: Request) -> str:
    """The caller's address; IPv6 callers are grouped by their /64 network."""
    # Cloud Run appends the real address last. Earlier entries come from the
    # caller and can be made up.
    forwarded = request.headers.get("x-forwarded-for", "").split(",")[-1].strip()
    raw = forwarded or (request.client.host if request.client else "unknown")
    try:
        address = ipaddress.ip_address(raw)
    except ValueError:
        return raw
    if isinstance(address, ipaddress.IPv6Address):
        return str(ipaddress.ip_network((address, 64), strict=False))
    return raw


def _retry_after(
    key: tuple[str, str],
    *,
    cost: int,
    limit: int,
    seconds: int,
    item: str | None = None,
) -> int:
    """Count `cost` against a fixed window. Returns 0 when allowed, else a wait.

    An `item` already counted in this window is free.
    """
    now = time.monotonic()
    started, used, seen = _windows.get(key, (now, 0, set()))
    if now - started >= seconds:
        started, used, seen = now, 0, set()
    # The hash, because the caller chooses how long the name is.
    mark = hash(item) if item is not None else None
    if mark in seen:
        return 0
    if used + cost > limit:
        return max(1, int(seconds - (now - started)))
    if mark is not None:
        seen.add(mark)
    _windows[key] = (started, used + cost, seen)
    _windows.move_to_end(key)
    while len(_windows) > _MAX_TRACKED:
        _windows.popitem(last=False)
    return 0


class RateLimitMiddleware:
    """Slows bulk copying and floods. Counts live in memory, per server instance."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] == "OPTIONS":
            await self.app(scope, receive, send)
            return
        path = scope["path"]
        if _UNCOUNTED.match(path):
            await self.app(scope, receive, send)
            return

        settings = get_settings()
        request = Request(scope)
        visitor = client_key(request)
        wait = _retry_after(
            (visitor, "all"),
            cost=1,
            limit=settings.public_requests_per_minute,
            seconds=60,
        )
        story_cost = 0
        # A story is counted once an hour, however many of its parts are asked
        # for: a class behind one address often opens the same one together.
        story = _STORY_PATH.match(path)
        if story:
            story_cost = 1
        elif (
            _FULL_LIST_PATH.match(path)
            and request.query_params.get("summary", "").lower() != "true"
        ):
            story_cost = _FULL_LIST_COST
        if not wait and story_cost:
            wait = _retry_after(
                (visitor, "stories"),
                cost=story_cost,
                limit=settings.public_stories_per_hour,
                seconds=3600,
                item=story[1] if story else None,
            )
        if wait:
            response = JSONResponse(
                {"detail": "Too many requests. Please wait a little and try again."},
                status_code=429,
                headers={"Retry-After": str(wait)},
            )
            await response(scope, receive, send)
            return
        await self.app(scope, receive, send)
