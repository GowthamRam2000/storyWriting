from __future__ import annotations

import asyncio
import json
import time
from collections import deque
from collections.abc import AsyncIterator
from typing import Any

import httpx
import structlog

from app.config import Settings, get_settings

logger = structlog.get_logger()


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
    ) -> str:
        if not self.settings.sarvam_api_key:
            raise RuntimeError("SARVAM_API_KEY is not configured")

        model_name = model or self.settings.sarvam_model
        url = f"{self.settings.sarvam_base_url.rstrip('/')}/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "api-subscription-key": self.settings.sarvam_api_key,
        }
        payload = {
            "model": model_name,
            "messages": messages,
            "temperature": temperature,
            "top_p": self.settings.sarvam_top_p,
            "max_tokens": max_tokens,
        }
        reasoning_effort = self.settings.sarvam_reasoning_effort.strip().lower()
        if reasoning_effort in {"none", "off", "disabled"}:
            payload["reasoning_effort"] = None
        elif reasoning_effort in {"low", "medium", "high"}:
            payload["reasoning_effort"] = reasoning_effort

        logger.info(
            "sarvam.chat.start",
            model=model_name,
            message_count=len(messages),
            max_tokens=max_tokens,
        )
        await self._respect_rate_limit()
        async with httpx.AsyncClient(
            timeout=self.settings.sarvam_timeout_seconds
        ) as client:
            response = await client.post(url, headers=headers, json=payload)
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
        if not content:
            raise RuntimeError("Sarvam returned no assistant content")
        logger.info("sarvam.chat.done", model=model_name, content_length=len(content))
        return content.strip()

    async def chat_stream(
        self,
        messages: list[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 900,
    ) -> AsyncIterator[str]:
        """Yield assistant content deltas from an OpenAI-style SSE stream."""
        if not self.settings.sarvam_api_key:
            raise RuntimeError("SARVAM_API_KEY is not configured")

        model_name = model or self.settings.sarvam_model
        url = f"{self.settings.sarvam_base_url.rstrip('/')}/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "api-subscription-key": self.settings.sarvam_api_key,
        }
        payload = self._chat_payload(
            model_name,
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        payload["stream"] = True

        logger.info(
            "sarvam.chat_stream.start",
            model=model_name,
            message_count=len(messages),
            max_tokens=max_tokens,
        )
        await self._respect_rate_limit()
        total = 0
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
                delta = self._parse_stream_line(line)
                if delta is None:
                    continue
                if delta == "":
                    break
                total += len(delta)
                yield delta
        logger.info("sarvam.chat_stream.done", model=model_name, content_length=total)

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
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": model_name,
            "messages": messages,
            "temperature": temperature,
            "top_p": self.settings.sarvam_top_p,
            "max_tokens": max_tokens,
        }
        reasoning_effort = self.settings.sarvam_reasoning_effort.strip().lower()
        if reasoning_effort in {"none", "off", "disabled"}:
            payload["reasoning_effort"] = None
        elif reasoning_effort in {"low", "medium", "high"}:
            payload["reasoning_effort"] = reasoning_effort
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
