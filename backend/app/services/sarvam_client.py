from __future__ import annotations

import asyncio
import hashlib
import json
import time
from collections import deque
from collections.abc import AsyncIterator
from typing import Any

import httpx
import structlog

from app.config import Settings, get_settings

logger = structlog.get_logger()

# V2 is the current OpenAI-compatible endpoint; /v1 is legacy.
CHAT_PATH = "/v2/chat/completions"
# Sarvam documents 429/502/503 as retry-with-backoff.
RETRYABLE_STATUS = frozenset({429, 502, 503})
MAX_ATTEMPTS = 3


class SarvamClient:
    """Thin async client for Sarvam chat completions."""

    _rate_lock = asyncio.Lock()
    _request_times: deque[float] = deque()

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    async def chat(
        self,
        messages: list[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 900,
        response_format: dict[str, Any] | None = None,
        session_key: str | None = None,
    ) -> str:
        content, _ = await self.chat_with_usage(
            messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format=response_format,
            session_key=session_key,
        )
        return content

    async def chat_with_usage(
        self,
        messages: list[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 900,
        response_format: dict[str, Any] | None = None,
        session_key: str | None = None,
    ) -> tuple[str, dict[str, Any]]:
        """Return the assistant content plus the raw `usage` object (may be {})."""
        if not self.settings.sarvam_api_key:
            raise RuntimeError("SARVAM_API_KEY is not configured")

        model_name = model or self.settings.sarvam_model
        url = f"{self.settings.sarvam_base_url.rstrip('/')}{CHAT_PATH}"
        headers = self._headers(session_key)
        payload = self._chat_payload(
            model_name,
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format=response_format,
        )

        logger.info(
            "sarvam.chat.start",
            model=model_name,
            message_count=len(messages),
            max_tokens=max_tokens,
            reasoning_effort=payload.get("reasoning_effort"),
            structured=response_format is not None,
        )
        async with httpx.AsyncClient(
            timeout=self.settings.sarvam_timeout_seconds
        ) as client:
            for attempt in range(1, MAX_ATTEMPTS + 1):
                await self._respect_rate_limit()
                response = await client.post(url, headers=headers, json=payload)
                if (
                    response.status_code not in RETRYABLE_STATUS
                    or attempt == MAX_ATTEMPTS
                ):
                    break
                logger.warning(
                    "sarvam.chat.retry",
                    model=model_name,
                    status_code=response.status_code,
                    attempt=attempt,
                )
                await asyncio.sleep(self._retry_delay(response, attempt))
        if response.status_code >= 400:
            logger.warning(
                "sarvam.chat.http_error",
                model=model_name,
                status_code=response.status_code,
                body=response.text[:500],
            )
            response.raise_for_status()

        data = response.json()
        content = self._extract_content(data)
        usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
        if not content:
            choices = data.get("choices")
            first = choices[0] if isinstance(choices, list) and choices else {}
            logger.warning(
                "sarvam.chat.empty_content",
                model=model_name,
                finish_reason=first.get("finish_reason")
                if isinstance(first, dict)
                else None,
                **self._usage_fields(usage),
                reasoning_tokens=(usage.get("completion_tokens_details") or {}).get(
                    "reasoning_tokens"
                ),
            )
            raise RuntimeError("Sarvam returned no assistant content")
        logger.info(
            "sarvam.chat.done",
            model=model_name,
            content_length=len(content),
            **self._usage_fields(usage),
        )
        return content.strip(), usage

    async def chat_stream(
        self,
        messages: list[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 900,
        session_key: str | None = None,
    ) -> AsyncIterator[str]:
        """Yield assistant content deltas from an OpenAI-style SSE stream."""
        if not self.settings.sarvam_api_key:
            raise RuntimeError("SARVAM_API_KEY is not configured")

        model_name = model or self.settings.sarvam_model
        url = f"{self.settings.sarvam_base_url.rstrip('/')}{CHAT_PATH}"
        headers = self._headers(session_key)
        payload = self._chat_payload(
            model_name,
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        payload["stream"] = True
        # Without this V2 sends no usage chunk, so cache hits go unlogged.
        payload["stream_options"] = {"include_usage": True}

        logger.info(
            "sarvam.chat_stream.start",
            model=model_name,
            message_count=len(messages),
            max_tokens=max_tokens,
        )
        await self._respect_rate_limit()
        total = 0
        usage: dict[str, Any] = {}
        async with (
            httpx.AsyncClient(timeout=self.settings.sarvam_timeout_seconds) as client,
            client.stream("POST", url, headers=headers, json=payload) as response,
        ):
            if response.status_code >= 400:
                body = (await response.aread())[:500]
                logger.warning(
                    "sarvam.chat_stream.http_error",
                    model=model_name,
                    status_code=response.status_code,
                    body=body.decode("utf-8", "replace"),
                )
                response.raise_for_status()
            async for line in response.aiter_lines():
                chunk_usage = self._parse_stream_usage(line)
                if chunk_usage:
                    usage = chunk_usage
                delta = self._parse_stream_line(line)
                if delta is None:
                    continue
                if delta == "":
                    break
                total += len(delta)
                yield delta
        logger.info(
            "sarvam.chat_stream.done",
            model=model_name,
            content_length=total,
            **self._usage_fields(usage),
        )

    def _headers(self, session_key: str | None) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "api-subscription-key": self.settings.sarvam_api_key,
        }
        if session_key:
            # Routes a conversation's turns together so the prompt cache is
            # reused. Hashed because Sarvam asks for an opaque value.
            headers["x-session-affinity"] = hashlib.sha256(
                session_key.encode()
            ).hexdigest()[:32]
        return headers

    @staticmethod
    def _retry_delay(response: httpx.Response, attempt: int) -> float:
        retry_after = response.headers.get("retry-after", "")
        if retry_after.isdigit():
            return min(float(retry_after), 10.0)
        return 0.5 * 2 ** (attempt - 1)

    @staticmethod
    def _usage_fields(usage: dict[str, Any]) -> dict[str, Any]:
        """Token counts for logging; cached_tokens is None on a cache miss."""
        if not usage:
            return {}
        details = usage.get("prompt_tokens_details")
        cached = details.get("cached_tokens") if isinstance(details, dict) else None
        return {
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "cached_tokens": cached,
        }

    @staticmethod
    def _parse_stream_usage(line: str) -> dict[str, Any] | None:
        """Return the `usage` object if this SSE chunk carries one."""
        stripped = line.strip()
        if not stripped.startswith("data:") or '"usage"' not in stripped:
            return None
        try:
            payload = json.loads(stripped[len("data:") :].strip())
        except json.JSONDecodeError:
            return None
        usage = payload.get("usage") if isinstance(payload, dict) else None
        return usage if isinstance(usage, dict) and usage else None

    @staticmethod
    def _parse_stream_line(line: str) -> str | None:
        """Return a content delta, "" for [DONE], or None for lines to skip."""
        stripped = line.strip()
        if not stripped.startswith("data:"):
            return None
        data = stripped[len("data:") :].strip()
        if not data:
            return None
        if data == "[DONE]":
            return ""
        try:
            payload = json.loads(data)
        except json.JSONDecodeError:
            return None
        choices = payload.get("choices")
        if not isinstance(choices, list) or not choices:
            return None
        first = choices[0]
        if not isinstance(first, dict):
            return None
        delta = first.get("delta")
        if isinstance(delta, dict):
            content = delta.get("content")
            if isinstance(content, str) and content:
                return content
        message = first.get("message")
        if isinstance(message, dict):
            content = message.get("content")
            if isinstance(content, str) and content:
                return content
        text = first.get("text")
        if isinstance(text, str) and text:
            return text
        return None

    def _chat_payload(
        self,
        model_name: str,
        messages: list[dict[str, str]],
        *,
        temperature: float,
        max_tokens: int,
        response_format: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        # Sarvam advises tuning temperature or top_p, not both.
        if self.settings.sarvam_top_p < 1.0:
            payload["top_p"] = self.settings.sarvam_top_p
        reasoning_effort = self.settings.sarvam_reasoning_effort.strip().lower()
        if reasoning_effort in {"off", "disabled"}:
            reasoning_effort = "none"
        # On V2 the string "none" disables reasoning; null or an omitted field
        # leaves it on (the reverse of V1) and can spend the whole max_tokens
        # budget on reasoning, returning no content.
        if reasoning_effort in {"none", "low", "medium", "high", "max"}:
            payload["reasoning_effort"] = reasoning_effort
        else:
            payload["reasoning_effort"] = "none"
        if response_format is not None:
            payload["response_format"] = response_format
        return payload

    async def _respect_rate_limit(self) -> None:
        max_rpm = self.settings.sarvam_max_requests_per_minute
        if max_rpm <= 0:
            return
        while True:
            async with self._rate_lock:
                now = time.monotonic()
                while self._request_times and now - self._request_times[0] >= 60.0:
                    self._request_times.popleft()
                if len(self._request_times) < max_rpm:
                    self._request_times.append(now)
                    return
                sleep_for = max(0.1, 60.0 - (now - self._request_times[0]))
            await asyncio.sleep(sleep_for)

    @staticmethod
    def _extract_content(data: dict[str, Any]) -> str:
        choices = data.get("choices")
        if isinstance(choices, list) and choices:
            first = choices[0]
            if isinstance(first, dict):
                message = first.get("message")
                if isinstance(message, dict):
                    content = message.get("content")
                    if isinstance(content, str) and content.strip():
                        return content
                    if isinstance(content, list):
                        parts = [
                            part.get("text", "")
                            for part in content
                            if isinstance(part, dict)
                        ]
                        joined = "\n".join(part for part in parts if part)
                        if joined.strip():
                            return joined
                text = first.get("text")
                if isinstance(text, str) and text.strip():
                    return text
        output_text = data.get("output_text")
        if isinstance(output_text, str) and output_text.strip():
            return output_text
        output = data.get("output")
        if isinstance(output, str) and output.strip():
            return output
        return ""
