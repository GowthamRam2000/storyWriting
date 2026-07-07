from __future__ import annotations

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
async def test_sarvam_client_omits_disabled_reasoning_effort(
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
            sarvam_model="sarvam-30b",
            sarvam_reasoning_effort="none",
        )
    )

    answer = await client.chat(
        [{"role": "user", "content": "What did Chola ships trade?"}],
        max_tokens=200,
    )

    assert answer == "A short answer."
    assert "reasoning_effort" not in captured["json"]
    assert captured["headers"]["api-subscription-key"] == "test-key"
    assert "Authorization" not in captured["headers"]
