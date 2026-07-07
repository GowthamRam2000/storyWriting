from __future__ import annotations

from typing import Annotated, Literal

import httpx
import structlog
from fastapi import APIRouter, Depends, HTTPException, Path, status
from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from app.config import Settings
from app.dependencies import (
    get_firestore_service,
    get_sarvam_client,
    get_settings_dep,
    verify_firebase_token,
)
from app.models.base import to_camel
from app.services.firestore import FirestoreService
from app.services.sarvam_client import SarvamClient

logger = structlog.get_logger()
router = APIRouter()


class ReaderQaMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)


class ReaderQaRequest(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    question: str = Field(min_length=1, max_length=1200)
    page_number: int | None = Field(
        default=None,
        ge=1,
        le=24,
        validation_alias=AliasChoices("page_number", "pageNumber"),
    )
    conversation: list[ReaderQaMessage] = Field(default_factory=list, max_length=8)


class ReaderQaResponse(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    answer: str
    model: str
    story_id: str
    page_number: int | None = None
    daily_remaining: int
    daily_limit: int


def _messages_for_request(
    *,
    body: ReaderQaRequest,
) -> list[dict[str, str]]:
    messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": (
                "You are a concise, warm Q&A assistant for young readers of Indian "
                "historical fiction. Answer only questions about the story being read, "
                "Indian history, empires, places, culture, trade, daily life, art, "
                "religion, vocabulary, and historically relevant context. If the user "
                "asks an unrelated general question, politely say you can help only "
                "with the story and its historical world. Do not pretend fictional "
                "story details are historical facts. When answering history questions, "
                "distinguish known history from uncertainty. Give the final answer "
                "directly in the response content (not in the reasoning). Keep answers "
                "specific and usually under 160 words unless the user asks for detail."
            ),
        },
    ]
    for item in body.conversation[-6:]:
        messages.append({"role": item.role, "content": item.content})
    messages.append({"role": "user", "content": body.question.strip()})
    return messages


@router.post("/stories/{story_id}/reader-qa", response_model=ReaderQaResponse)
async def ask_reader_question(
    story_id: Annotated[str, Path(min_length=1, max_length=160)],
    body: ReaderQaRequest,
    token: Annotated[dict[str, object], Depends(verify_firebase_token)],
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    sarvam: Annotated[SarvamClient, Depends(get_sarvam_client)],
    settings: Annotated[Settings, Depends(get_settings_dep)],
) -> ReaderQaResponse:
    user_id = str(token.get("uid") or "")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
        )
    if not settings.sarvam_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Reader Q&A is not configured",
        )

    quota = await firestore.consume_reader_qa_quota(
        user_id,
        daily_limit=settings.reader_qa_daily_limit,
    )
    if not quota["allowed"]:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Daily Q&A limit reached",
        )

    messages = _messages_for_request(
        body=body,
    )

    try:
        answer = await sarvam.chat(
            messages,
            model=settings.sarvam_model,
            temperature=0.25,
            max_tokens=settings.reader_qa_max_tokens,
        )
    except RuntimeError as exc:
        await firestore.refund_reader_qa_quota(user_id)
        logger.warning("reader_qa.sarvam_runtime_error", story_id=story_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Reader Q&A model request failed",
        ) from exc
    except httpx.HTTPStatusError as exc:
        await firestore.refund_reader_qa_quota(user_id)
        logger.warning(
            "reader_qa.sarvam_http_error",
            story_id=story_id,
            status_code=exc.response.status_code,
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Reader Q&A model request failed",
        ) from exc
    except httpx.TimeoutException as exc:
        await firestore.refund_reader_qa_quota(user_id)
        logger.warning("reader_qa.sarvam_timeout", story_id=story_id)
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Reader Q&A model timed out",
        ) from exc

    return ReaderQaResponse(
        answer=answer,
        model=settings.sarvam_model,
        story_id=story_id,
        page_number=body.page_number,
        daily_remaining=int(quota["remaining"]),
        daily_limit=int(quota["limit"]),
    )
