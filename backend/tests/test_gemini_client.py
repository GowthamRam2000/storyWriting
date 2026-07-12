"""Tests for GeminiClient.embed."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from app.config import Settings
from app.services.gemini_client import GeminiClient


class _StubEmbedding:
    def __init__(self, values: list[float]) -> None:
        self.values = values


class _StubModels:
    def __init__(self, vectors: list[list[float]]) -> None:
        self.vectors = vectors
        self.calls: list[dict[str, Any]] = []

    def embed_content(self, *, model: str, contents: list[str], config: Any) -> Any:
        self.calls.append({"model": model, "contents": contents, "config": config})
        return SimpleNamespace(embeddings=[_StubEmbedding(v) for v in self.vectors])


class _StubGenaiClient:
    def __init__(self, vectors: list[list[float]]) -> None:
        self.models = _StubModels(vectors)


@pytest.mark.asyncio
async def test_embed_empty_texts_short_circuits_without_calling_sdk() -> None:
    client = GeminiClient(Settings(_env_file=None))
    result = await client.embed([])
    assert result == []


@pytest.mark.asyncio
async def test_embed_returns_list_of_vectors_using_configured_model() -> None:
    settings = Settings(_env_file=None, embedding_model="text-embedding-005")
    client = GeminiClient(settings)
    stub = _StubGenaiClient([[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]])
    client._client = stub  # bypass real SDK client construction

    result = await client.embed(["first text", "second text"])

    assert result == [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]
    call = stub.models.calls[0]
    assert call["model"] == "text-embedding-005"
    assert call["contents"] == ["first text", "second text"]


@pytest.mark.asyncio
async def test_embed_handles_missing_values_gracefully() -> None:
    client = GeminiClient(Settings(_env_file=None))
    stub = _StubGenaiClient([[]])
    client._client = stub

    result = await client.embed(["text"])

    assert result == [[]]
