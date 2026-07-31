"""Ollama Cloud client for story generation and QA."""

from __future__ import annotations

import asyncio
import contextlib
import re
from typing import Any

import httpx
import ollama
import structlog

from app.config import Settings, get_settings

logger = structlog.get_logger()

_INLINE_THINKING_RE = re.compile(
    r"<(?:think|thinking)\b[^>]*>.*?</(?:think|thinking)>\s*",
    flags=re.IGNORECASE | re.DOTALL,
)


def is_kimi_k2_model(model: str) -> bool:
    """Return whether the model follows Kimi K2.x fixed sampling rules."""
    normalized = model.lower()
    return "kimi-k2.6" in normalized or "kimi-k2.5" in normalized


def effective_temperature(model: str, temperature: float, think: bool) -> float:
    """Normalize temperature for providers with fixed sampling constraints."""
    if is_kimi_k2_model(model):
        return 1.0 if think else 0.6
    return temperature


def strip_inline_thinking(text: str) -> str:
    """Remove inline reasoning blocks some Ollama-hosted models leak in content."""
    if not text:
        return ""
    return _INLINE_THINKING_RE.sub("", text).strip()


async def _log_progress(model: str, method: str) -> None:
    """Log waiting messages every 60s for long-running model requests."""
    for seconds in range(60, 3600, 60):
        await asyncio.sleep(60)
        logger.info(
            "ollama.still_waiting",
            model=model,
            method=method,
            elapsed_seconds=seconds,
        )


@contextlib.asynccontextmanager
async def _progress_heartbeat(model: str, method: str) -> Any:
    """Emit a still-waiting heartbeat while a long model call is in flight so a
    slow whole-story pass has interim visibility before it hits the timeout."""
    task = asyncio.create_task(_log_progress(model, method))
    try:
        yield
    finally:
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await task


class OllamaClient:
    """Async wrapper around the official Ollama Python client."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._client: ollama.AsyncClient | None = None

    @property
    def client(self) -> ollama.AsyncClient:
        if self._client is None:
            headers = {"Authorization": f"Bearer {self.settings.ollama_cloud_api_key}"}
            timeout_seconds = self.settings.ollama_request_timeout_seconds
            transport_timeout = httpx.Timeout(
                connect=30.0,
                read=timeout_seconds + 30.0,
                write=30.0,
                pool=30.0,
            )
            self._client = ollama.AsyncClient(
                host=self.settings.ollama_cloud_base_url,
                headers=headers,
                timeout=transport_timeout,
            )
        return self._client

    def _extract_content(
        self,
        msg: Any,
        *,
        allow_thinking_fallback: bool = True,
    ) -> str:
        """Extract text content from an Ollama Message object.

        Thinking-mode models (qwen3.5) put reasoning in ``message.thinking``
        and the final answer in ``message.content``.  When thinking is
        disabled via ``think=False``, content is populated normally.
        For free-form prose/debug calls, an empty content field can fall back
        to thinking. Structured JSON callers disable that fallback so hidden
        reasoning is not misread as the final JSON answer.
        """
        if isinstance(msg, dict):
            content = msg.get("content", "") or ""
            thinking = msg.get("thinking", "") or ""
        else:
            content = getattr(msg, "content", "") or ""
            thinking = getattr(msg, "thinking", "") or ""

        content = strip_inline_thinking(str(content))
        thinking = strip_inline_thinking(str(thinking))

        if content.strip():
            return content
        if allow_thinking_fallback and thinking.strip():
            # Model used thinking but produced no separate content — return thinking
            return thinking
        return ""

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
        think: bool = False,
        num_ctx: int | None = None,
        allow_thinking_fallback: bool = True,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Send a chat request and return the full response dict.

        By default ``think=False`` to disable thinking mode on models
        like qwen3.5, which otherwise consume the token budget on
        internal reasoning.  Pass ``think=True`` to enable it.

        ``num_ctx`` sets the context window explicitly (defaults to
        ``ollama_num_ctx``); without it Ollama auto-picks a small window and
        silently truncates long whole-story prompts.
        """
        temperature = effective_temperature(model, temperature, think)
        context_window = num_ctx or self.settings.ollama_num_ctx
        logger.info(
            "ollama.chat.start",
            model=model,
            message_count=len(messages),
            temperature=temperature,
            max_tokens=max_tokens,
            think=think,
            num_ctx=context_window,
        )
        try:
            async with (
                _progress_heartbeat(model, "chat"),
                asyncio.timeout(self.settings.ollama_request_timeout_seconds),
            ):
                response = await self.client.chat(
                    model=model,
                    messages=messages,
                    think=think,
                    options={
                        "temperature": temperature,
                        "num_predict": max_tokens,
                        "num_ctx": context_window,
                    },
                    **kwargs,
                )
            result = dict(response)

            # Normalize message: always expose .content with the actual text
            msg = result.get("message")
            if msg is not None:
                raw = self._extract_content(
                    msg,
                    allow_thinking_fallback=allow_thinking_fallback,
                )
                if isinstance(msg, dict):
                    msg["content"] = raw
                elif hasattr(msg, "model_fields_set"):
                    object.__setattr__(msg, "content", raw)
                result["message"] = msg

            logger.info(
                "ollama.chat.done",
                model=model,
                prompt_tokens=result.get("prompt_eval_count"),
                completion_tokens=result.get("eval_count"),
                done_reason=result.get("done_reason"),
            )
            return result
        except ollama.ResponseError as e:
            logger.error(
                "ollama.chat.error",
                model=model,
                status_code=e.status_code,
                error=e.error,
            )
            # 503 = server overloaded; add extra sleep before retry
            if e.status_code == 503:
                await asyncio.sleep(5)
            raise
        except TimeoutError:
            logger.error(
                "ollama.chat.timeout",
                model=model,
                timeout_seconds=self.settings.ollama_request_timeout_seconds,
            )
            raise

    async def generate(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        think: bool = False,
        num_ctx: int | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Send a generate request (single-turn prompt)."""
        temperature = effective_temperature(model, temperature, think)
        context_window = num_ctx or self.settings.ollama_num_ctx
        logger.info(
            "ollama.generate.start",
            model=model,
            prompt_length=len(prompt),
            temperature=temperature,
            max_tokens=max_tokens,
            num_ctx=context_window,
        )
        try:
            async with (
                _progress_heartbeat(model, "generate"),
                asyncio.timeout(self.settings.ollama_request_timeout_seconds),
            ):
                response = await self.client.generate(
                    model=model,
                    prompt=prompt,
                    think=think,
                    options={
                        "temperature": temperature,
                        "num_predict": max_tokens,
                        "num_ctx": context_window,
                    },
                    **kwargs,
                )
            result = dict(response)
            if isinstance(result.get("response"), str):
                result["response"] = strip_inline_thinking(result["response"])
            logger.info(
                "ollama.generate.done",
                model=model,
                prompt_tokens=result.get("prompt_eval_count"),
                completion_tokens=result.get("eval_count"),
            )
            return result
        except ollama.ResponseError as e:
            logger.error(
                "ollama.generate.error",
                model=model,
                status_code=e.status_code,
                error=e.error,
            )
            raise
        except TimeoutError:
            logger.error(
                "ollama.generate.timeout",
                model=model,
                timeout_seconds=self.settings.ollama_request_timeout_seconds,
            )
            raise
