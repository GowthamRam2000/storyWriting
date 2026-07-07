from __future__ import annotations

import asyncio
import time
from collections import deque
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
        if reasoning_effort not in {"low", "medium", "high"}:
            reasoning_effort = "low"
        payload["reasoning_effort"] = reasoning_effort

        logger.info(
            "sarvam.chat.start",
            model=model_name,
            message_count=len(messages),
            max_tokens=max_tokens,
        )
        await self._respect_rate_limit()
        async with httpx.AsyncClient(timeout=self.settings.sarvam_timeout_seconds) as client:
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
                    # Sarvam reasoning models may leave content null and put the
                    # chain-of-thought in reasoning_content. Fall back to the last
                    # non-empty paragraph of the reasoning so we never return empty.
                    reasoning = message.get("reasoning_content")
                    if isinstance(reasoning, str) and reasoning.strip():
                        paragraphs = [p.strip() for p in reasoning.split("\n") if p.strip()]
                        return paragraphs[-1] if paragraphs else reasoning.strip()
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
