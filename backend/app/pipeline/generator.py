"""High-level API to run the story generation pipeline."""

from __future__ import annotations

from typing import Any

import structlog

from app.config import get_settings
from app.pipeline.graph import build_story_graph
from app.pipeline.state import StoryState

logger = structlog.get_logger()


class StoryGenerator:
    """Generate a story for an empire using the LangGraph pipeline."""

    def __init__(self) -> None:
        self.graph = build_story_graph()

    async def generate(
        self,
        empire_id: str,
        target_age: int = 14,
        genre_tags: list[str] | None = None,
        target_page_count: int | None = None,
        avoid_story_briefs: list[str] | None = None,
        premise_directive: dict[str, Any] | None = None,
    ) -> StoryState:
        """Run the full pipeline and return the final state."""
        settings = get_settings()
        preferred_page_count = (
            target_page_count
            if target_page_count is not None
            else settings.story_page_count or None
        )
        initial_state: StoryState = {
            "empire_id": empire_id,
            "empire": None,
            "target_age": target_age,
            "genre_tags": genre_tags or ["historical fiction", "adventure"],
            "target_page_count": preferred_page_count,
            "page_count_min": settings.story_page_count_min,
            "page_count_max": settings.story_page_count_max,
            "page_min_words": settings.story_page_min_words,
            "page_target_min_words": settings.story_page_target_min_words,
            "page_target_max_words": settings.story_page_target_max_words,
            "page_max_words": settings.story_page_max_words,
            "existing_story_briefs": avoid_story_briefs or [],
            "existing_story_memories": [],
            "premise_directive": premise_directive,
            "story_id": "",
            "title": "",
            "subtitle": "",
            "summary": "",
            "story_bible": {},
            "outline_review": {},
            "story_memory": {},
            "story_engine": {},
            "quality_issues": [],
            "outline": "",
            "pages": [],
            "page_continuity_state": {},
            # QA individual scores
            "content_valid": False,
            "content_report": {},
            "historical_score": 0.0,
            "tone_score": 0.0,
            "coherence_score": 0.0,
            "continuity_score": 0.0,
            "literary_score": 0.0,
            "historical_report": {},
            "tone_report": {},
            "coherence_report": {},
            "continuity_report": {},
            "literary_report": {},
            # Aggregated QA
            "qa_reports": [],
            "qa_score": 0.0,
            "qa_passed": False,
            # Images
            "image_prompts": [],
            "image_qa_score": 0.0,
            "image_qa_passed": False,
            "image_qa_report": {},
            "image_visual_qa_report": {},
            "image_urls": [],
            # Revision control
            "revision_count": 0,
            "max_revisions": 3,
            "story_doctor_done": False,
            "story_doctor_report": {},
            "adversarial_repair_done": False,
            "adversarial_repair_report": {},
            "line_edit_done": False,
            "line_edit_report": {},
            "ai_prose_pass_done": False,
            "ai_prose_pass_report": {},
            # Control
            "generation_status": "pending",
            "error": None,
        }

        logger.info("story_generator.start", empire_id=empire_id, target_age=target_age)
        result: StoryState = await self.graph.ainvoke(initial_state)
        logger.info(
            "story_generator.done",
            empire_id=empire_id,
            story_id=result.get("story_id"),
            status=result.get("generation_status"),
            qa_score=result.get("qa_score"),
            historical_score=result.get("historical_score"),
            tone_score=result.get("tone_score"),
            coherence_score=result.get("coherence_score"),
            continuity_score=result.get("continuity_score"),
            pages=len(result.get("pages", [])),
            revision_count=result.get("revision_count", 0),
        )
        return result
