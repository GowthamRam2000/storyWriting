"""LLM story writer client via the configured provider."""

from __future__ import annotations

from typing import Any

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import Settings, get_settings
from app.services.gemini_client import GeminiClient
from app.services.ollama_client import OllamaClient, is_kimi_k2_model

logger = structlog.get_logger()


def is_gemini_model(model: str) -> bool:
    return model.lower().startswith("gemini-")


class StoryLLMClient:
    """Async story writer via Gemini Vertex or Ollama Cloud.

    The selected model name determines the provider: ``gemini-*`` models use
    the Google GenAI SDK, while other model names use Ollama.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.ollama = OllamaClient(settings)
        self.gemini = GeminiClient(settings)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=4, max=60),
        reraise=True,
    )
    async def write_story(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        think: bool = True,
        response_format: str | None = "json",
        response_schema: Any | None = None,
        response_json_schema: Any | None = None,
        tools: list[Any] | None = None,
        automatic_function_calling: Any | None = None,
        thinking_budget: int | None = None,
        cache_context: str | None = None,
        cache_display_name: str | None = None,
    ) -> dict[str, Any]:
        """Generate story text using the configured story writer model.

        By default thinking is enabled so the model can reason through
        plot and character decisions when the provider supports it.
        """
        model = model or self.settings.story_writer_model
        temp = (
            temperature
            if temperature is not None
            else self.settings.story_writer_temperature
        )
        tokens = (
            max_tokens
            if max_tokens is not None
            else self.settings.story_writer_max_tokens
        )

        logger.info(
            "llm.write_story.start", model=model, max_tokens=tokens, think=think
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            if is_gemini_model(model):
                mime_type = "application/json" if response_format == "json" else "text/plain"
                content = await self.gemini.generate(
                    model=model,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=temp,
                    max_tokens=tokens,
                    response_mime_type=mime_type,
                    response_schema=response_schema,
                    response_json_schema=response_json_schema,
                    tools=tools,
                    automatic_function_calling=automatic_function_calling,
                    thinking_budget=(
                        (
                            thinking_budget
                            if thinking_budget is not None
                            else self.settings.gemini_outline_thinking_budget
                        )
                        if think
                        else 0
                    ),
                    cache_context=cache_context,
                    cache_display_name=cache_display_name,
                )
                response = {
                    "message": {"content": content},
                    "eval_count": len(content.split()),
                    "provider": "gemini",
                    "done_reason": "stop",
                }
                logger.info(
                    "llm.write_story.done",
                    model=model,
                    content_length=len(content),
                    prompt_tokens=None,
                    completion_tokens=response.get("eval_count"),
                )
                return {"content": content, "raw_response": response}

            if response_format is None:
                if is_kimi_k2_model(model):
                    response = await self.ollama.chat(
                        model=model,
                        messages=messages,
                        temperature=temp,
                        max_tokens=tokens,
                        think=think,
                    )
                    message = response.get("message", {})
                    if isinstance(message, dict):
                        content = message.get("content", "")
                    else:
                        content = getattr(message, "content", "")
                else:
                    prompt = (
                        f"{system_prompt}\n\n"
                        f"USER REQUEST:\n{user_prompt}\n\n"
                        "FINAL ANSWER ONLY:"
                    )
                    response = await self.ollama.generate(
                        model=model,
                        prompt=prompt,
                        temperature=temp,
                        max_tokens=tokens,
                        think=think,
                    )
                    content = str(response.get("response", "") or "")
            else:
                response = await self.ollama.chat(
                    model=model,
                    messages=messages,
                    temperature=temp,
                    max_tokens=tokens,
                    think=think,
                    format=response_format,
                    allow_thinking_fallback=False,
                )
                message = response.get("message", {})
                if isinstance(message, dict):
                    content = message.get("content", "")
                else:
                    content = getattr(message, "content", "")
            logger.info(
                "llm.write_story.done",
                model=model,
                content_length=len(content),
                prompt_tokens=response.get("prompt_eval_count"),
                completion_tokens=response.get("eval_count"),
            )
            return {"content": content, "raw_response": response}
        except Exception as e:
            logger.error("llm.write_story.error", model=model, error=str(e))
            raise

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=4, max=60),
        reraise=True,
    )
    async def write_page(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        think: bool | None = None,
        thinking_budget: int | None = None,
        cache_context: str | None = None,
        cache_display_name: str | None = None,
    ) -> dict[str, Any]:
        """Generate story page text using the configured page writer model."""
        model = model or self.settings.page_writer_model
        temp = (
            temperature
            if temperature is not None
            else self.settings.page_writer_temperature
        )
        tokens = (
            max_tokens
            if max_tokens is not None
            else self.settings.page_writer_max_tokens
        )
        use_think = (
            think
            if think is not None
            else self.settings.page_writer_think
        )

        logger.info(
            "llm.write_page.start", model=model, max_tokens=tokens, think=use_think
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            if is_gemini_model(model):
                content = await self.gemini.generate(
                    model=model,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=temp,
                    max_tokens=tokens,
                    response_mime_type="text/plain",
                    thinking_budget=(
                        (
                            thinking_budget
                            if thinking_budget is not None
                            else self.settings.gemini_page_thinking_budget
                        )
                        if use_think
                        else 0
                    ),
                    cache_context=cache_context,
                    cache_display_name=cache_display_name,
                )
                response = {
                    "message": {"content": content},
                    "eval_count": len(content.split()),
                    "provider": "gemini",
                    "done_reason": "stop",
                }
                logger.info(
                    "llm.write_page.done",
                    model=model,
                    content_length=len(content),
                    prompt_tokens=None,
                    completion_tokens=response.get("eval_count"),
                )
                return {"content": content, "raw_response": response}

            response = await self.ollama.chat(
                model=model,
                messages=messages,
                temperature=temp,
                max_tokens=tokens,
                think=use_think,
            )
            message = response.get("message", {})
            if isinstance(message, dict):
                content = message.get("content", "")
            else:
                content = getattr(message, "content", "")
            logger.info(
                "llm.write_page.done",
                model=model,
                content_length=len(content),
                prompt_tokens=response.get("prompt_eval_count"),
                completion_tokens=response.get("eval_count"),
            )
            return {"content": content, "raw_response": response}
        except Exception as e:
            logger.error("llm.write_page.error", model=model, error=str(e))
            raise

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=2, min=4, max=60),
        reraise=True,
    )
    async def generate_image_prompt(
        self,
        scene_description: str,
        empire_specifics: str,
    ) -> str:
        """Generate an Imagen-ready prompt for a story image."""
        model = self.settings.flash_model
        temp = self.settings.flash_temperature
        tokens = self.settings.flash_max_tokens

        system = (
            "You are an expert prompt engineer for AI image generation. "
            "Compose concise, vivid prompts in the Raja Ravi Varma oil painting style. "
            "Return ONLY the image prompt text, no extra commentary."
        )
        user = (
            f"Scene: {scene_description}\n"
            f"Empire details: {empire_specifics}\n"
            f"Style: Raja Ravi Varma oil painting, classical Indian royal court, "
            f"dramatic chiaroscuro, rich jewel tones, intricate silk garments with gold zari, "
            f"highly detailed expressive faces, masterpiece quality, 4K."
        )

        if is_gemini_model(model):
            content = await self.gemini.generate(
                model=model,
                system_prompt=system,
                user_prompt=user,
                temperature=temp,
                max_tokens=tokens,
                response_mime_type="text/plain",
                thinking_budget=self.settings.gemini_image_prompt_thinking_budget,
            )
        else:
            response = await self.ollama.chat(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=temp,
                max_tokens=tokens,
                think=False,
            )
            message = response.get("message", {})
            if isinstance(message, dict):
                content = message.get("content", "")
            else:
                content = getattr(message, "content", "")
        return str(content).strip()
