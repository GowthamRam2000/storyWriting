"""LangGraph state definition for story generation."""

from __future__ import annotations

from typing import Annotated, Any, TypedDict

from app.models.empire import Empire
from app.models.page import Page


def _merge_qa_reports(
    existing: list[dict[str, Any]],
    new: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Append new QA reports rather than replacing."""
    return existing + new


class StoryState(TypedDict):
    """Shared state passed between LangGraph nodes."""

    # Input
    empire_id: str
    empire: Empire | None
    target_age: int
    genre_tags: list[str]
    target_page_count: int | None
    page_count_min: int
    page_count_max: int
    page_min_words: int
    page_target_min_words: int
    page_target_max_words: int
    page_max_words: int
    existing_story_briefs: list[str]
    existing_story_memories: list[dict[str, Any]]
    # Commissioned catalog premise (storyCatalog entry) binding this story, if any
    premise_directive: dict[str, Any] | None

    # Story metadata
    story_id: str
    title: str
    subtitle: str
    summary: str
    story_bible: dict[str, Any]
    outline_review: dict[str, Any]
    story_memory: dict[str, Any]
    story_engine: dict[str, Any]
    quality_issues: list[str]
    tool_reports: dict[str, Any]
    tool_report_text: str

    # Content
    outline: str
    pages: list[Page]
    page_continuity_state: dict[str, Any]

    # QA — individual scores from each agent
    content_valid: bool
    content_report: dict[str, Any]
    historical_score: float
    tone_score: float
    coherence_score: float
    continuity_score: float
    literary_score: float
    historical_report: dict[str, Any]
    tone_report: dict[str, Any]
    coherence_report: dict[str, Any]
    continuity_report: dict[str, Any]
    literary_report: dict[str, Any]
    # Advisory hostile-editor pass: never gates, feeds revision/doctor
    adversarial_score: float
    adversarial_report: dict[str, Any]

    # Aggregated QA
    qa_reports: Annotated[list[dict[str, Any]], _merge_qa_reports]
    qa_score: float
    qa_passed: bool
    qa_adversarial_only_failure: bool

    # Images
    image_prompts: list[str]
    image_qa_score: float
    image_qa_passed: bool
    image_qa_report: dict[str, Any]
    image_visual_qa_report: dict[str, Any]
    image_urls: list[str]

    # Revision control
    revision_count: int
    max_revisions: int
    story_doctor_done: bool
    story_doctor_report: dict[str, Any]
    adversarial_repair_done: bool
    adversarial_repair_report: dict[str, Any]
    line_edit_done: bool
    line_edit_report: dict[str, Any]
    ai_prose_pass_done: bool
    ai_prose_pass_report: dict[str, Any]

    # Control
    generation_status: str
    error: str | None
