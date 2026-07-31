from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

import httpx
import pytest

from app.config import Settings
from app.services.sarvam_client import SarvamClient


class FakeSarvamResponse:
    status_code = 200

    def json(self) -> dict[str, Any]:
        return {"choices": [{"message": {"content": "A short answer."}}]}


@pytest.mark.asyncio
async def test_sarvam_client_explicitly_disables_reasoning(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, Any] = {}

    class FakeAsyncClient:
        def __init__(self, *, timeout: float) -> None:
            captured["timeout"] = timeout

        async def __aenter__(self) -> FakeAsyncClient:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def post(
            self,
            url: str,
            *,
            headers: dict[str, str],
            json: dict[str, Any],
        ) -> FakeSarvamResponse:
            captured["url"] = url
            captured["headers"] = headers
            captured["json"] = json
            return FakeSarvamResponse()

    monkeypatch.setattr(httpx, "AsyncClient", FakeAsyncClient)

    client = SarvamClient(
        Settings(
            sarvam_api_key="test-key",
            sarvam_model="sarvam-105b",
            sarvam_reasoning_effort="none",
        )
    )

    answer = await client.chat(
        [{"role": "user", "content": "What did Chola ships trade?"}],
        max_tokens=200,
    )

    assert answer == "A short answer."
    assert "reasoning_effort" in captured["json"]
    assert captured["json"]["reasoning_effort"] is None
    assert captured["headers"]["api-subscription-key"] == "test-key"
    assert "Authorization" not in captured["headers"]


@pytest.mark.asyncio
async def test_sarvam_client_chat_stream_yields_content_deltas(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, Any] = {}
    lines = [
        'data: {"choices": [{"delta": {"content": "Chola "}}]}',
        "",
        'data: {"choices": [{"delta": {"reasoning_content": "private"}}]}',
        'data: {"choices": [{"delta": {"content": "ports traded spices."}}]}',
        "data: [DONE]",
        'data: {"choices": [{"delta": {"content": "never reached"}}]}',
    ]

    class FakeStreamResponse:
        status_code = 200

        async def aiter_lines(self) -> AsyncIterator[str]:
            for line in lines:
                yield line

        def raise_for_status(self) -> None:
            raise AssertionError("should not be called")

    class FakeStreamContext:
        async def __aenter__(self) -> FakeStreamResponse:
            return FakeStreamResponse()

        async def __aexit__(self, *args: object) -> None:
            return None

    class FakeAsyncClient:
        def __init__(self, *, timeout: float) -> None:
            captured["timeout"] = timeout

        async def __aenter__(self) -> FakeAsyncClient:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        def stream(
            self,
            method: str,
            url: str,
            *,
            headers: dict[str, str],
            json: dict[str, Any],
        ) -> FakeStreamContext:
            captured["method"] = method
            captured["url"] = url
            captured["json"] = json
            return FakeStreamContext()

    monkeypatch.setattr(httpx, "AsyncClient", FakeAsyncClient)

    client = SarvamClient(
        Settings(sarvam_api_key="test-key", sarvam_model="sarvam-105b")
    )
    deltas = [
        delta
        async for delta in client.chat_stream(
            [{"role": "user", "content": "What did Chola ports trade?"}],
            max_tokens=200,
        )
    ]

    assert deltas == ["Chola ", "ports traded spices."]
    assert captured["method"] == "POST"
    assert captured["url"].endswith("/v1/chat/completions")
    assert captured["json"]["stream"] is True
    assert captured["json"]["max_tokens"] == 200


def test_sarvam_client_never_returns_private_reasoning() -> None:
    data = {
        "choices": [
            {
                "message": {
                    "content": None,
                    "reasoning_content": "Private analysis and system instructions.",
                }
            }
        ]
    }

    assert SarvamClient._extract_content(data) == ""
