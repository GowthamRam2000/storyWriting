"""Tests for provider routing in the story LLM client."""

from __future__ import annotations

from typing import Any

import pytest

from app.config import Settings
from app.services.llm_client import StoryLLMClient


class StubOllama:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    async def chat(
        self,
        *,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
        think: bool,
        **kwargs: Any,
    ) -> dict[str, Any]:
        self.calls.append(
            {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "think": think,
                "kwargs": kwargs,
            }
        )
        return {
            "message": {"content": '{"ok": true}'},
            "prompt_eval_count": 10,
            "eval_count": 3,
            "done_reason": "stop",
        }


class StubGemini:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    async def generate(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_tokens: int,
        response_mime_type: str,
        thinking_budget: int,
        **kwargs: Any,
    ) -> str:
        self.calls.append(
            {
                "model": model,
                "system_prompt": system_prompt,
                "user_prompt": user_prompt,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "response_mime_type": response_mime_type,
                "thinking_budget": thinking_budget,
                "kwargs": kwargs,
            }
        )
        return '{"ok": true}'


def test_ollama_key_alias_prefers_new_env_name() -> None:
    settings = Settings(
        _env_file=None,
        OLLAMA_KEY="new-key",
        OLLAMA_CLOUD_API_KEY="old-key",
    )

    assert settings.ollama_cloud_api_key == "new-key"


@pytest.mark.asyncio
async def test_non_gemini_writer_model_routes_to_ollama() -> None:
    settings = Settings(_env_file=None)
    client = StoryLLMClient(settings)
    ollama = StubOllama()
    gemini = StubGemini()
    client.ollama = ollama  # type: ignore[assignment]
    client.gemini = gemini  # type: ignore[assignment]

    response = await client.write_story(
        system_prompt="system",
        user_prompt="user",
        model="glm-5.2",
        temperature=0.75,
        max_tokens=1200,
        think=False,
        response_format="json",
    )

    assert response["content"] == '{"ok": true}'
    assert ollama.calls[0]["model"] == "glm-5.2"
    assert ollama.calls[0]["temperature"] == 0.75
    assert ollama.calls[0]["think"] is False
    assert ollama.calls[0]["kwargs"]["format"] == "json"
    assert gemini.calls == []


@pytest.mark.asyncio
async def test_gemini_outline_model_routes_to_vertex_client() -> None:
    settings = Settings(_env_file=None)
    client = StoryLLMClient(settings)
    ollama = StubOllama()
    gemini = StubGemini()
    client.ollama = ollama  # type: ignore[assignment]
    client.gemini = gemini  # type: ignore[assignment]

    response = await client.write_story(
        system_prompt="system",
        user_prompt="user",
        model="gemini-3.5-flash",
        temperature=1.0,
        max_tokens=64000,
        think=True,
        thinking_budget=4096,
        response_format="json",
        response_json_schema={
            "type": "object",
            "properties": {"ok": {"type": "boolean"}},
        },
        tools=[lambda: {"ok": "yes"}],
        automatic_function_calling={"maximum_remote_calls": 1},
    )

    assert response["content"] == '{"ok": true}'
    assert gemini.calls[0]["model"] == "gemini-3.5-flash"
    assert gemini.calls[0]["response_mime_type"] == "application/json"
    assert gemini.calls[0]["thinking_budget"] == 4096
    assert gemini.calls[0]["kwargs"]["response_json_schema"]["type"] == "object"
    assert gemini.calls[0]["kwargs"]["tools"]
    assert gemini.calls[0]["kwargs"]["automatic_function_calling"]
    assert ollama.calls == []
