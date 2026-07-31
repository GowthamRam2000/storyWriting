"""Google Gemini text generation client."""

from __future__ import annotations

import asyncio
import hashlib
import re
from typing import Any

import structlog
from google import genai
from google.genai import types

from app.config import Settings, get_settings

logger = structlog.get_logger()


class GeminiClient:
    """Async wrapper around Google GenAI SDK for Gemini text generation."""

    _cache_lock = asyncio.Lock()
    _cache_names: dict[str, str] = {}

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._client: genai.Client | None = None

    @property
    def client(self) -> genai.Client:
        if self._client is None:
            if self.settings.gemini_use_vertex_ai:
                project = (
                    self.settings.gemini_vertex_project_id
                    or self.settings.vertex_ai_project_id
                    or self.settings.firebase_project_id
                    or self.settings.firestore_project_id
                )
                if not project:
                    raise RuntimeError(
                        "GEMINI_VERTEX_PROJECT_ID or FIREBASE_PROJECT_ID is required "
                        "when GEMINI_USE_VERTEX_AI=true"
                    )
                self._client = genai.Client(
                    vertexai=True,
                    project=project,
                    location=self.settings.gemini_vertex_location or "global",
                )
            else:
                if not self.settings.gemini_api_key:
                    raise RuntimeError(
                        "GEMINI_API_KEY is required when GEMINI_USE_VERTEX_AI=false"
                    )
                self._client = genai.Client(api_key=self.settings.gemini_api_key)
        return self._client

    async def _to_thread_with_timeout(
        self,
        event: str,
        model_name: str,
        func: Any,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        timeout_seconds = self.settings.gemini_request_timeout_seconds
        try:
            return await asyncio.wait_for(
                asyncio.to_thread(func, *args, **kwargs),
                timeout=timeout_seconds,
            )
        except TimeoutError:
            logger.error(
                f"{event}.timeout",
                model=model_name,
                timeout_seconds=timeout_seconds,
            )
            raise

    def _cache_key(
        self,
        *,
        model: str,
        system_prompt: str,
        cache_context: str,
    ) -> str:
        payload = f"{model}\0{system_prompt}\0{cache_context}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    async def _cached_content_name(
        self,
        *,
        model: str,
        system_prompt: str,
        cache_context: str | None,
        cache_display_name: str | None,
    ) -> str | None:
        if not self.settings.gemini_cache_enabled or not cache_context:
            return None
        cache_chars = len(system_prompt) + len(cache_context)
        if cache_chars < self.settings.gemini_cache_min_chars:
            return None

        key = self._cache_key(
            model=model,
            system_prompt=system_prompt,
            cache_context=cache_context,
        )
        async with self._cache_lock:
            existing = self._cache_names.get(key)
            if existing:
                logger.info(
                    "gemini.cache.reuse",
                    model=model,
                    cache_name=existing,
                    cache_chars=cache_chars,
                )
                return existing

            safe_name = re.sub(
                r"[^a-zA-Z0-9_.-]+", "-", cache_display_name or "story-cache"
            )
            display_name = f"{safe_name[:48]}-{key[:10]}"
            try:
                cached = await self._to_thread_with_timeout(
                    "gemini.cache.create",
                    model,
                    self.client.caches.create,
                    model=model,
                    config=types.CreateCachedContentConfig(
                        contents=cache_context,
                        system_instruction=system_prompt,
                        display_name=display_name,
                        ttl=f"{self.settings.gemini_cache_ttl_seconds}s",
                    ),
                )
                cache_name = str(cached.name or "")
                if not cache_name:
                    logger.warning("gemini.cache.empty_name", model=model)
                    return None
                self._cache_names[key] = cache_name
                logger.info(
                    "gemini.cache.created",
                    model=model,
                    cache_name=cache_name,
                    cache_chars=cache_chars,
                    usage_metadata=str(cached.usage_metadata)
                    if cached.usage_metadata
                    else "N/A",
                )
                return cache_name
            except Exception as e:
                logger.warning(
                    "gemini.cache.create_failed",
                    model=model,
                    cache_chars=cache_chars,
                    error=str(e)[:300],
                )
                return None

    async def generate(
        self,
        *,
        model: str | None = None,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.8,
        max_tokens: int = 64000,
        response_mime_type: str = "application/json",
        response_schema: Any | None = None,
        response_json_schema: Any | None = None,
        tools: list[Any] | None = None,
        tool_config: types.ToolConfig | None = None,
        automatic_function_calling: types.AutomaticFunctionCallingConfig | None = None,
        thinking_budget: int | None = None,
        cache_context: str | None = None,
        cache_display_name: str | None = None,
    ) -> str:
        """Generate text using Gemini model. Returns the response text."""
        selected_model = model or self.settings.gemini_text_model
        cache_allowed = not (tools or tool_config or automatic_function_calling)
        cached_content = (
            await self._cached_content_name(
                model=selected_model,
                system_prompt=system_prompt,
                cache_context=cache_context,
                cache_display_name=cache_display_name,
            )
            if cache_allowed
            else None
        )
        config_kwargs: dict[str, Any] = {
            "temperature": temperature,
            "max_output_tokens": max_tokens,
            "response_mime_type": response_mime_type,
        }
        if response_schema is not None:
            config_kwargs["response_schema"] = response_schema
        if response_json_schema is not None:
            config_kwargs["response_json_schema"] = response_json_schema
        if tools:
            config_kwargs["tools"] = tools
        if tool_config is not None:
            config_kwargs["tool_config"] = tool_config
        if automatic_function_calling is not None:
            config_kwargs["automatic_function_calling"] = automatic_function_calling
        if cached_content:
            config_kwargs["cached_content"] = cached_content
        else:
            config_kwargs["system_instruction"] = system_prompt
        if thinking_budget is not None:
            config_kwargs["thinking_config"] = types.ThinkingConfig(
                include_thoughts=False,
                thinking_budget=thinking_budget,
            )
        effective_user_prompt = user_prompt
        if cache_context and not cached_content:
            effective_user_prompt = (
                "CONTEXT (inline fallback because no explicit cache was used):\n"
                f"{cache_context}\n\n"
                "LIVE REQUEST:\n"
                f"{user_prompt}"
            )

        logger.info(
            "gemini.generate.start",
            model=selected_model,
            backend="vertex" if self.settings.gemini_use_vertex_ai else "api_key",
            temperature=temperature,
            max_tokens=max_tokens,
            thinking_budget=thinking_budget,
            prompt_length=len(effective_user_prompt),
            mime_type=response_mime_type,
            cached=bool(cached_content),
            schema=bool(response_schema or response_json_schema),
            tools=bool(tools),
        )
        try:
            response = await self._to_thread_with_timeout(
                "gemini.generate",
                selected_model,
                self.client.models.generate_content,
                model=selected_model,
                contents=effective_user_prompt,
                config=types.GenerateContentConfig(**config_kwargs),
            )
            text = response.text or ""
            logger.info(
                "gemini.generate.done",
                model=selected_model,
                content_length=len(text),
                usage_metadata=str(response.usage_metadata)
                if response.usage_metadata
                else "N/A",
            )
            return text
        except Exception as e:
            logger.error("gemini.generate.error", model=selected_model, error=str(e))
            raise

    async def generate_with_image(
        self,
        *,
        model: str | None = None,
        system_prompt: str,
        user_prompt: str,
        image_bytes: bytes,
        image_mime_type: str = "image/jpeg",
        temperature: float = 0.2,
        max_tokens: int = 4096,
        response_mime_type: str = "application/json",
        response_schema: Any | None = None,
        response_json_schema: Any | None = None,
        thinking_budget: int | None = None,
    ) -> str:
        """Generate text from a text prompt plus one image."""
        selected_model = model or self.settings.gemini_text_model
        config_kwargs: dict[str, Any] = {
            "temperature": temperature,
            "max_output_tokens": max_tokens,
            "system_instruction": system_prompt,
            "response_mime_type": response_mime_type,
        }
        if response_schema is not None:
            config_kwargs["response_schema"] = response_schema
        if response_json_schema is not None:
            config_kwargs["response_json_schema"] = response_json_schema
        if thinking_budget is not None:
            config_kwargs["thinking_config"] = types.ThinkingConfig(
                include_thoughts=False,
                thinking_budget=thinking_budget,
            )
        logger.info(
            "gemini.generate_with_image.start",
            model=selected_model,
            backend="vertex" if self.settings.gemini_use_vertex_ai else "api_key",
            temperature=temperature,
            max_tokens=max_tokens,
            thinking_budget=thinking_budget,
            prompt_length=len(user_prompt),
            image_bytes=len(image_bytes),
            mime_type=response_mime_type,
        )
        try:
            response = await self._to_thread_with_timeout(
                "gemini.generate_with_image",
                selected_model,
                self.client.models.generate_content,
                model=selected_model,
                contents=[
                    types.Part.from_text(text=user_prompt),
                    types.Part.from_bytes(data=image_bytes, mime_type=image_mime_type),
                ],
                config=types.GenerateContentConfig(**config_kwargs),
            )
            text = response.text or ""
            logger.info(
                "gemini.generate_with_image.done",
                model=selected_model,
                content_length=len(text),
                usage_metadata=str(response.usage_metadata)
                if response.usage_metadata
                else "N/A",
            )
            return text
        except Exception as e:
            logger.error(
                "gemini.generate_with_image.error", model=selected_model, error=str(e)
            )
            raise

    async def embed(
        self,
        texts: list[str],
        *,
        model: str | None = None,
        task_type: str = "SEMANTIC_SIMILARITY",
    ) -> list[list[float]]:
        """Embed a batch of texts. Returns one vector per input text."""
        if not texts:
            return []
        selected_model = model or self.settings.embedding_model
        logger.info(
            "gemini.embed.start",
            model=selected_model,
            texts=len(texts),
            task_type=task_type,
        )
        try:
            response = await self._to_thread_with_timeout(
                "gemini.embed",
                selected_model,
                self.client.models.embed_content,
                model=selected_model,
                contents=texts,
                config=types.EmbedContentConfig(task_type=task_type),
            )
            vectors = [list(e.values or []) for e in (response.embeddings or [])]
            logger.info("gemini.embed.done", model=selected_model, vectors=len(vectors))
            return vectors
        except Exception as e:
            logger.error("gemini.embed.error", model=selected_model, error=str(e))
            raise

    async def chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        response_format: str | None = None,
        thinking_budget: int | None = None,
        cache_context: str | None = None,
        cache_display_name: str | None = None,
    ) -> dict[str, Any]:
        """Chat-compatible wrapper for Gemini.

        Accepts a list of messages (Ollama-style dicts) and returns an
        Ollama-compatible response dict so callers like ``_run_qa`` do not
        need to change their parsing helpers.
        """
        system_prompt = ""
        user_prompt = ""
        for msg in messages:
            role = msg.get("role", "")
            if role == "system":
                system_prompt = msg.get("content", "")
            elif role == "user":
                user_prompt = msg.get("content", "")

        mime_type = "application/json" if response_format == "json" else "text/plain"
        text = await self.generate(
            model=model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            response_mime_type=mime_type,
            thinking_budget=thinking_budget,
            cache_context=cache_context,
            cache_display_name=cache_display_name,
        )
        # Ollama-compatible shape so _extract_qa_content works unchanged
        return {
            "message": {"content": text},
            "eval_count": len(text.split()),
        }
