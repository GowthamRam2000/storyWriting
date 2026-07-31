"""LangGraph state graph definition for story generation.

Flow:
  load_empire → generate_outline → write_pages → content_validator
    → optional line_edit_story / ai_prose_pass for repetition and AI-prose issues
    → historical_qa → tone_qa → coherence_qa → continuity_qa (sequential to avoid rate limits)
    → qa_aggregator
    → revision_router (conditional):
        passed & not polished → story_doctor → content_validator
        passed & hostile editor still unhappy → adversarial_repair → content_validator
        passed & polished → generate_image_prompts
        failed & revisions < 3 → revise_story → (back to content_validator)
        failed & revisions >= 3 → save_failed
    → generate_images → save_story → END
"""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, StateGraph

from app.pipeline.nodes import (
    adversarial_repair,
    ai_prose_pass,
    content_quality_router,
    content_validator,
    generate_image_prompts,
    generate_images,
    generate_outline,
    image_qa,
    image_qa_router,
    line_edit_story,
    load_empire,
    qa_aggregator,
    revise_story,
    revision_router,
    run_all_qa,
    save_failed,
    save_story,
    story_doctor,
    write_pages,
)
from app.pipeline.state import StoryState


def _failed_or(next_node: str):
    """Return a router that stops early failures instead of continuing."""

    def route(state: StoryState) -> str:
        if state.get("generation_status") == "failed" or state.get("error"):
            return "save_failed"
        return next_node

    return route


def build_story_graph() -> Any:
    """Build and return the compiled LangGraph state graph."""
    graph = StateGraph(StoryState)

    # --- Nodes ---
    graph.add_node("load_empire", load_empire)
    graph.add_node("generate_outline", generate_outline)
    graph.add_node("write_pages", write_pages)
    graph.add_node("content_validator", content_validator)

    # QA agents run in parallel (Gemini 3 has high RPM)
    graph.add_node("run_all_qa", run_all_qa)

    # Aggregation and routing
    graph.add_node("qa_aggregator", qa_aggregator)
    graph.add_node("story_doctor", story_doctor)
    graph.add_node("adversarial_repair", adversarial_repair)
    graph.add_node("line_edit_story", line_edit_story)
    graph.add_node("ai_prose_pass", ai_prose_pass)
    graph.add_node("revise_story", revise_story)
    graph.add_node("save_failed", save_failed)

    # Image pipeline
    graph.add_node("generate_image_prompts", generate_image_prompts)
    graph.add_node("image_qa", image_qa)
    graph.add_node("generate_images", generate_images)
    graph.add_node("save_story", save_story)

    # --- Edges ---
    # Linear flow: start → outline → pages → validator → QA → aggregator
    graph.set_entry_point("load_empire")
    graph.add_conditional_edges(
        "load_empire",
        _failed_or("generate_outline"),
        {
            "generate_outline": "generate_outline",
            "save_failed": "save_failed",
        },
    )
    graph.add_conditional_edges(
        "generate_outline",
        _failed_or("write_pages"),
        {
            "write_pages": "write_pages",
            "save_failed": "save_failed",
        },
    )
    graph.add_conditional_edges(
        "write_pages",
        _failed_or("content_validator"),
        {
            "content_validator": "content_validator",
            "save_failed": "save_failed",
        },
    )
    graph.add_conditional_edges(
        "content_validator",
        content_quality_router,
        {
            "line_edit_story": "line_edit_story",
            "ai_prose_pass": "ai_prose_pass",
            "run_all_qa": "run_all_qa",
            "save_failed": "save_failed",
        },
    )
    graph.add_edge("line_edit_story", "content_validator")
    graph.add_edge("ai_prose_pass", "content_validator")
    graph.add_edge("run_all_qa", "qa_aggregator")

    # Conditional: aggregator → pass | revise | fail
    graph.add_conditional_edges(
        "qa_aggregator",
        revision_router,
        {
            "story_doctor": "story_doctor",
            "adversarial_repair": "adversarial_repair",
            "generate_image_prompts": "generate_image_prompts",
            "revise_story": "revise_story",
            "save_failed": "save_failed",
        },
    )

    # Revision loop: revise → back to validator → QA again
    graph.add_edge("revise_story", "content_validator")
    graph.add_edge("story_doctor", "content_validator")
    graph.add_edge("adversarial_repair", "content_validator")

    # Image pipeline → image QA → generate → save → END
    graph.add_edge("generate_image_prompts", "image_qa")
    graph.add_conditional_edges(
        "image_qa",
        image_qa_router,
        {
            "generate_images": "generate_images",
            "save_failed": "save_failed",
        },
    )
    graph.add_edge("generate_images", "save_story")
    graph.add_edge("save_story", END)

    # Failed terminal
    graph.add_edge("save_failed", END)

    return graph.compile()
