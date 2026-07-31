"""LangGraph pipeline tests with mocked external services."""

from __future__ import annotations

import json
from typing import Any

import pytest

from app.config import Settings
from app.models.empire import Empire
from app.models.page import Page
from app.models.story import Story
from app.pipeline.generator import StoryGenerator
from app.pipeline.graph import _failed_or
from app.pipeline.nodes import (
    _banned_phrase_hits,
    _build_story_tool_report,
    _character_descriptions_for_image,
    _clean_page_content,
    _combine_truncated_page,
    _dedupe_qa_reports_latest,
    _fallback_image_prompt,
    _format_story_tool_report,
    _generate_one_image_prompt,
    _generate_story_memory,
    _image_qa_passes,
    _image_repair_prompt,
    _image_required_anchors,
    _image_visual_qa_passes,
    _line_edit_trigger_issues,
    _outline_quality_issues,
    _pacing_bounds,
    _page_count_distribution,
    _page_pacing_bounds_map,
    _page_quality_issues,
    _parse_json,
    _premise_directive_prompt,
    _qa_cache_context,
    _qa_full_text_from_state,
    _repair_image_prompt_against_page,
    _sanitize_image_prompt_for_imagen,
    _select_image_pages,
    _story_bible_sweep,
    _structured_json_think_allowed,
    _visual_qa_anchors_for_image_prompt,
    adversarial_editor_qa,
    content_quality_router,
    content_validator,
    generate_outline,
    historical_qa,
    image_qa_router,
    literary_qa,
    qa_aggregator,
    revision_router,
    save_failed,
    save_story,
    write_pages,
)
from app.pipeline.prompts import STORY_OUTLINE_PROMPT, STORY_WRITER_SYSTEM
from app.services.ollama_client import (
    OllamaClient,
    effective_temperature,
    is_kimi_k2_model,
    strip_inline_thinking,
)


def test_parse_json_salvages_trailing_garbage() -> None:
    # Real failure shape from the adversarial editor at temperature 1.0:
    # valid JSON followed by stray fragments before the closing brace.
    raw = (
        "{\n"
        '  "overall_score": 0.78,\n'
        '  "passed": false,\n'
        '  "issues_found": ["Page 1: repeated dialogue-tag formula"],\n'
        '  "worst_habit": "Repetitive tag formulas."\n'
        'to prose construction."\n'
        '."\n'
        "}"
    )
    parsed = _parse_json(raw)
    assert not parsed.get("_parse_fallback")
    assert parsed["overall_score"] == 0.78
    assert parsed["worst_habit"] == "Repetitive tag formulas."


def test_graph_failure_router_stops_failed_states() -> None:
    router = _failed_or("write_pages")

    assert (
        router({"generation_status": "failed", "error": "parse failed"})
        == "save_failed"
    )
    assert router({"generation_status": "generating", "error": None}) == "write_pages"


class PipelineFirestore:
    saved_story: Story | None = None

    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        self.empire = Empire(
            id="chola-empire",
            name="Chola Empire",
            name_native="Chola",
            time_period="c. 300 BCE - 1279 CE",
            region="South India",
            capital=["Thanjavur"],
            overview="A maritime empire of temples, ships, and bronze art.",
            tags=["maritime", "bronze", "temple"],
            story_count=20,
            published_story_count=0,
        )

    async def get_empire(self, empire_id: str) -> Empire | None:
        return self.empire if empire_id == "chola-empire" else None

    async def create_story(self, story: Story) -> None:
        PipelineFirestore.saved_story = story

    async def update_empire(self, _empire_id: str, _data: dict[str, Any]) -> None:
        return None

    async def increment_published_story_count(self, _empire_id: str) -> None:
        return None

    async def create_failed_story(self, story: Story) -> None:
        PipelineFirestore.saved_story = story

    async def create_story_memory(self, story_id: str, memory: dict[str, Any]) -> None:
        return None

    async def list_story_memories_by_empire(
        self, empire_id: str, limit: int = 100
    ) -> list[dict[str, Any]]:
        return []

    async def list_story_memories(self, limit: int = 100) -> list[dict[str, Any]]:
        return []

    async def list_stories_by_empire(
        self,
        empire_id: str,
        limit: int = 50,
        offset: int = 0,
        include_retired: bool = False,
    ) -> tuple[list[Story], int]:
        return [], 0


class FakeStoryLLMClient:
    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        self.page = 0

    async def write_page(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
        think: bool | None = None,
        **_kwargs: Any,
    ) -> dict[str, Any]:
        """Delegate to write_story for test compatibility."""
        return await self.write_story(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            think=think or True,
            response_format=None,
        )

    async def write_story(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
        think: bool = True,
        response_format: str | None = "json",
        **_kwargs: Any,
    ) -> dict[str, Any]:
        if "Create a detailed outline" in user_prompt:
            outline = {
                "title": "The River and the Bronze Bell",
                "subtitle": "A Chola tale of courage",
                "summary": "A young bronze apprentice follows the Kaveri to save a temple bell.",
                "story_bible": {
                    "protagonist": {
                        "name": "Arul",
                        "age": 14,
                        "want": "to prove his skill",
                        "fear": "disappointing the workshop",
                        "flaw": "rushes before listening",
                        "growth": "learns patience and courage",
                    },
                    "important_relationships": [
                        "Arul and Meena challenge each other with affection.",
                        "The old sculptor teaches through precise work.",
                    ],
                    "historical_anchors": [
                        "Chola bronze casting",
                        "Kaveri river trade",
                        "temple workshops",
                    ],
                    "continuity_rules": [
                        "Arul remains the apprentice protagonist.",
                        "The bell is the central object.",
                    ],
                    "named_entities": {
                        "mentor": "Master Ilango",
                        "captain": "Captain Maran",
                        "ship": "Kaveri Wind",
                        "main_object": "the bronze bell",
                    },
                    "name_rationale": "Arul and Meena are plausible Tamil names for a Chola-period story.",
                },
                "pages": [
                    {
                        "page_number": page,
                        "scene_description": f"Scene {page} beside the Kaveri",
                        "key_characters": ["Arul", "Meena"],
                        "emotional_tone": "hopeful",
                        "historical_fact_woven_in": "Chola bronze casting and river trade",
                        "character_turn": "Arul learns to listen before acting.",
                        "plot_turn": "A new problem emerges around the bell.",
                        "payoff_from_previous_hook": "The previous concern is answered through craft and conversation.",
                    }
                    for page in range(1, 11)
                ],
            }
            return {"content": json.dumps(outline), "raw_response": {}}

        prompt_text = f"{system_prompt}\n{user_prompt}"
        if "LITERARY QUALITY" in prompt_text or "CHILD APPEAL" in prompt_text:
            payload = {
                "overall_score": 0.93,
                "passed": True,
                "category_scores": {},
                "issues_found": [],
                "revision_suggestions": [],
            }
            return {"content": json.dumps(payload), "raw_response": {}}
        if "worst_habit" in prompt_text:
            # Adversarial editor: only QA prompt that requests worst_habit.
            payload = {
                "overall_score": 0.90,
                "passed": True,
                "issues_found": [],
                "revision_suggestions": [],
                "worst_habit": "None significant.",
            }
            return {"content": json.dumps(payload), "raw_response": {}}

        self.page += 1
        openings = [
            "Rain rang softly on the Kaveri while bronze lamps caught the morning light.",
            "Smoke curled above the riverbank as the apprentice carried the wax model.",
            "Morning drums crossed the workshop yard before the furnace doors opened.",
            "A pale wind moved over the water and stirred the lamp flames.",
            "Copper light spilled across the clay floor as Meena counted the tools.",
            "The old bell answered the rain with a low and patient note.",
            "River mist lifted from the quay while sailors tightened the ropes.",
            "Evening shadows gathered around the bronze as Arul made his choice.",
            "A thin bell note crossed the courtyard before anyone spoke.",
            "Fresh charcoal snapped in the furnace while the river wind cooled the doorway.",
        ]
        paragraph = (
            f"{openings[(self.page - 1) % len(openings)]} "
            "The river smelled of wet clay, sesame oil, and fresh-cut plantain leaves. "
            '"Listen carefully," Meena said, while Arul steadied the little wax model in his palm. '
            '"A bell remembers every hand that shaped it," the old sculptor replied. '
            "They crossed the workshop slowly, noticing the charcoal, the copper, and the careful patience of Chola craft. "
            "Arul wanted to rush, but Meena teased him into looking twice at every mark and every shadow. "
            "By dusk, the choice before them felt less like a lesson and more like a promise to the river. "
        )
        content = "\n\n".join(paragraph for _ in range(9))
        return {
            "content": json.dumps(
                {"content": content, "word_count": len(content.split())}
            ),
            "raw_response": {},
        }

    async def generate_image_prompt(
        self, scene_description: str, empire_specifics: str
    ) -> str:
        return f"Raja Ravi Varma style painting of {scene_description[:100]}. {empire_specifics}."


class EmptyThenValidStoryLLMClient:
    calls = 0

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    async def write_page(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
        think: bool | None = None,
        **_kwargs: Any,
    ) -> dict[str, Any]:
        return await self.write_story(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            think=think or True,
            response_format=None,
        )

    async def write_story(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
        think: bool = True,
        response_format: str | None = "json",
        **_kwargs: Any,
    ) -> dict[str, Any]:
        EmptyThenValidStoryLLMClient.calls += 1
        if EmptyThenValidStoryLLMClient.calls == 1:
            return {
                "content": "",
                "raw_response": {"done_reason": "stop", "eval_count": 3000},
            }
        paragraph = (
            "Rain rang softly on the Kaveri while bronze lamps caught the morning light. "
            "The workshop smelled of wet clay, sesame oil, and fresh-cut leaves. "
            '"Listen carefully," Meena said, while Arul steadied the wax model in his palm. '
            '"A bell remembers every hand that shaped it," the old sculptor replied. '
            "Arul wanted to rush, but the river outside seemed to breathe patience into the room. "
        )
        # 10 repeats clears the "standard" pacing floor (600 words) so this
        # fixture exercises only the empty-then-valid retry, not the
        # short-page extend path.
        content = "\n\n".join(paragraph for _ in range(10))
        return {"content": content, "raw_response": {"done_reason": "stop"}}


class TruncatedThenContinuationStoryLLMClient:
    calls = 0

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    async def write_page(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
        think: bool | None = None,
        **_kwargs: Any,
    ) -> dict[str, Any]:
        return await self.write_story(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            think=think or True,
            response_format=None,
        )

    async def write_story(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
        think: bool = True,
        response_format: str | None = "json",
        **_kwargs: Any,
    ) -> dict[str, Any]:
        TruncatedThenContinuationStoryLLMClient.calls += 1
        if (
            "CONTINUE THE TRUNCATED PAGE" in user_prompt
            or "ran out of space" in user_prompt
        ):
            paragraph = (
                "Maran looked at the repaired oar and then at Sendhan. "
                '"It holds," he said, quietly enough that only the gulls heard. '
                "The harbor bells answered from the far shore, and the boys stood "
                "together while the statue waited below, safe for one more tide. "
            )
            content = "\n\n".join(paragraph for _ in range(3))
            return {"content": content, "raw_response": {"done_reason": "stop"}}

        paragraph = (
            "Kadaram rose from the morning haze with pepper mats drying along the quay, "
            "bells rang through salt light and the smell of wet rope. "
            "Sendhan watched the factor inspect the statue while Maran stood beside him. "
            '"You did what you could," Maran said, though his eyes stayed on the bronze. '
            "The repaired ankle caught the light, imperfect and steady, and "
        )
        # 9 repeats plus the continuation clears the "standard" pacing floor
        # (600 words) on the first pass so this fixture exercises only the
        # truncation-continuation path, not a quality-issue retry or extend.
        content = "\n\n".join(paragraph for _ in range(9))
        return {"content": content, "raw_response": {"done_reason": "length"}}


class FakeOllamaClient:
    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        return None

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
        think: bool = False,
        **kwargs: Any,
    ) -> dict[str, Any]:
        system = messages[0]["content"]
        prompt_text = f"{system}\n{messages[-1]['content']}"
        if "HISTORICAL ACCURACY" in prompt_text:
            payload = {
                "overall_score": 0.93,
                "passed": True,
                "categories": {},
                "revision_suggestions": [],
            }
        elif "VOICE QUALITY" in prompt_text:
            payload = {
                "overall_score": 0.94,
                "passed": True,
                "checklist": {},
                "banned_words_found": [],
                "revision_suggestions": [],
            }
        elif "NARRATIVE STRUCTURE" in prompt_text:
            payload = {
                "overall_score": 0.91,
                "passed": True,
                "category_scores": {},
                "revision_suggestions": [],
            }
        elif "CONTINUITY" in prompt_text or "story bible" in prompt_text.lower():
            payload = {
                "overall_score": 0.92,
                "passed": True,
                "category_scores": {},
                "revision_suggestions": [],
            }
        elif "LITERARY QUALITY" in prompt_text or "CHILD APPEAL" in prompt_text:
            payload = {
                "overall_score": 0.93,
                "passed": True,
                "category_scores": {},
                "issues_found": [],
                "revision_suggestions": [],
            }
        elif "Validate this image prompt" in messages[-1]["content"]:
            payload = {
                "overall_score": 0.90,
                "passed": True,
                "issues": [],
                "revision_suggestions": [],
            }
        else:
            return {
                "message": {
                    "content": "Raja Ravi Varma oil painting style, Chola bronze workshop by the Kaveri, no text."
                }
            }
        return {"message": {"content": json.dumps(payload)}}


class FakeGeminiClient:
    """Mimics GeminiClient for pipeline tests."""

    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        self._fake = FakeOllamaClient()

    async def generate(
        self,
        *,
        model: str | None = None,
        system_prompt: str = "",
        user_prompt: str = "",
        temperature: float = 0.8,
        max_tokens: int = 64000,
        response_mime_type: str = "application/json",
        thinking_budget: int | None = None,
        **_kwargs: Any,
    ) -> str:
        if "Create a detailed outline" in user_prompt:
            outline = {
                "title": "The River and the Bronze Bell",
                "subtitle": "A Chola tale of courage",
                "summary": "A young bronze apprentice follows the Kaveri to save a temple bell.",
                "story_bible": {
                    "protagonist": {
                        "name": "Arul",
                        "age": 14,
                        "want": "to prove his skill",
                        "fear": "disappointing the workshop",
                        "flaw": "rushes before listening",
                        "growth": "learns patience and courage",
                    },
                    "important_relationships": [
                        "Arul and Meena challenge each other with affection.",
                        "The old sculptor teaches through precise work.",
                    ],
                    "historical_anchors": [
                        "Chola bronze casting",
                        "Kaveri river trade",
                        "temple workshops",
                    ],
                    "continuity_rules": [
                        "Arul remains the apprentice protagonist.",
                        "The bell is the central object.",
                    ],
                    "named_entities": {
                        "mentor": "Master Ilango",
                        "captain": "Captain Maran",
                        "ship": "Kaveri Wind",
                        "main_object": "the bronze bell",
                    },
                    "name_rationale": "Arul and Meena are plausible Tamil names for a Chola-period story.",
                },
                "pages": [
                    {
                        "page_number": page,
                        "scene_description": f"Scene {page} beside the Kaveri",
                        "key_characters": ["Arul", "Meena"],
                        "emotional_tone": "hopeful",
                        "historical_fact_woven_in": "Chola bronze casting and river trade",
                        "character_turn": "Arul learns to listen before acting.",
                        "plot_turn": "A new problem emerges around the bell.",
                        "payoff_from_previous_hook": "The previous concern is answered through craft and conversation.",
                    }
                    for page in range(1, 11)
                ],
            }
            return json.dumps(outline)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        result = await self._fake.chat(
            model or "gemini-3.5-flash", messages, temperature, max_tokens, think=False
        )
        return result["message"]["content"]

    async def generate_with_image(
        self,
        *,
        model: str | None = None,
        system_prompt: str = "",
        user_prompt: str = "",
        image_bytes: bytes = b"",
        image_mime_type: str = "image/jpeg",
        temperature: float = 0.2,
        max_tokens: int = 4096,
        response_mime_type: str = "application/json",
        thinking_budget: int | None = None,
    ) -> str:
        return json.dumps(
            {
                "overall_score": 0.9,
                "passed": True,
                "issues": [],
                "missing_anchors": [],
                "role_or_gender_errors": [],
                "central_object_present": True,
                "core_action_present": True,
            }
        )

    async def chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        response_format: str | None = None,
        thinking_budget: int | None = None,
    ) -> dict[str, Any]:
        return await self._fake.chat(
            model or "gemini-3.5-flash", messages, temperature, max_tokens, think=False
        )


class FakeImagenClient:
    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        return None

    async def generate_image(
        self,
        prompt: str,
        aspect_ratio: str = "3:4",
        number_of_images: int = 1,
        max_retries: int = 4,
    ) -> list[bytes]:
        return [b"fake-jpeg-bytes"]

    async def generate_image_and_upload(
        self,
        prompt: str,
        empire_id: str,
        story_id: str,
        page_number: int,
        storage: Any,
    ) -> str:
        return f"https://cdn.example.com/{empire_id}/{story_id}/page-{page_number}.jpg"


class FakeStorageService:
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    async def upload_image(
        self,
        image_bytes: bytes,
        empire_id: str,
        story_id: str,
        page_number: int,
        content_type: str = "image/jpeg",
    ) -> str:
        return f"https://cdn.example.com/{empire_id}/{story_id}/page-{page_number}.jpg"


def test_imagen_client_default_aspect_ratio_is_supported() -> None:
    from inspect import signature

    from app.services.imagen_client import ImagenClient

    assert signature(ImagenClient.generate_image).parameters[
        "aspect_ratio"
    ].default in {
        "1:1",
        "9:16",
        "16:9",
        "4:3",
        "3:4",
    }


def test_kimi_temperature_profile_uses_required_fixed_values() -> None:
    assert effective_temperature("kimi-k2.6:cloud", 0.1, think=True) == 1.0
    assert effective_temperature("kimi-k2.6:cloud", 0.1, think=False) == 0.6
    assert effective_temperature("qwen3.5:397b-cloud", 0.1, think=False) == 0.1
    assert is_kimi_k2_model("kimi-k2.6:cloud") is True


def test_ollama_structured_json_does_not_fall_back_to_thinking() -> None:
    client = OllamaClient(Settings())
    message = {
        "content": "",
        "thinking": "Thinking Process: long reasoning that is not valid final JSON",
    }

    assert client._extract_content(message, allow_thinking_fallback=False) == ""
    assert "Thinking Process" in client._extract_content(
        message,
        allow_thinking_fallback=True,
    )


def test_ollama_strips_inline_think_blocks_from_content() -> None:
    client = OllamaClient(Settings())
    message = {
        "content": "<think>good let me check every rule</think>\nFinal page prose.",
        "thinking": "",
    }

    assert strip_inline_thinking(message["content"]) == "Final page prose."
    assert client._extract_content(message) == "Final page prose."


def test_parse_json_strips_inline_think_blocks() -> None:
    parsed = _parse_json('<think>private reasoning</think>\n{"ok": true}')

    assert parsed == {"ok": True}


def test_qwen_short_structured_json_disables_thinking() -> None:
    assert _structured_json_think_allowed("qwen3.5:397b-cloud", 4096, True) is False
    assert _structured_json_think_allowed("qwen3.5:397b-cloud", 32000, True) is True
    assert _structured_json_think_allowed("glm-5.2", 4096, True) is True
    assert _structured_json_think_allowed("qwen3.5:397b-cloud", 32000, False) is False


def _complete_page_with_words(word_count: int) -> str:
    paragraph = (
        "Bronze dust glowed in the doorway while the river wind moved through the workshop. "
        '"Listen first," Meena said, and Arul lowered the hammer before striking again. '
        "The old sculptor watched the wax lines, the clay mold, and the careful fire. "
        "Every sound in the yard seemed to ask for patience, from the bell rope to the cart wheels. "
    )
    words = (paragraph.split() * ((word_count // len(paragraph.split())) + 1))[
        :word_count
    ]
    return (
        "\n\n".join(
            " ".join(words[index : index + 120]) for index in range(0, len(words), 120)
        )
        + "."
    )


def test_page_quality_accepts_slightly_long_complete_page() -> None:
    content = _complete_page_with_words(1540)

    issues = _page_quality_issues(
        content=content,
        word_count=1540,
        page_number=5,
        min_words=350,
        max_words=1500,
    )

    assert issues == []


def test_truncated_page_combiner_drops_dangling_cutoff_fragment() -> None:
    content_so_far = (
        "The rain answered nothing. He turned the key and went out into it, "
        "the harbor invisible beyond the downpour, the sea that led to Kadaram and S"
    )
    continuation = (
        "The sea would carry the bronze east if anything went wrong. "
        "By dawn, Sendhan understood the repair."
    )

    combined = _combine_truncated_page(content_so_far, continuation)

    assert "Kadaram and S" not in combined
    assert combined.endswith("By dawn, Sendhan understood the repair.")


def test_image_qa_passes_when_reports_pass_with_advisory_score() -> None:
    reports = [
        {"overall_score": 0.72, "passed": True, "issues": ["soft art-direction note"]},
        {"overall_score": 0.75, "passed": True, "issues": []},
    ]

    assert _image_qa_passes(reports) is True


def test_image_qa_router_does_not_fail_completed_story_for_prompt_advice() -> None:
    assert (
        image_qa_router(
            {
                "qa_passed": True,
                "image_prompts": ["Prompt with one questionable period detail."],
                "image_qa_passed": False,
                "image_qa_score": 0.72,
                "error": None,
            }
        )
        == "generate_images"
    )


def test_content_quality_router_runs_line_edit_after_story_doctor() -> None:
    route = content_quality_router(
        {
            "error": None,
            "generation_status": "content_validated",
            "content_valid": True,
            "story_doctor_done": True,
            "line_edit_done": False,
            "quality_issues": [
                "Repeated phrase appears 4 times: 'roar of the river'",
                "Repeated phrase appears 3 times: 'granite steps under rain'",
            ],
        }
    )

    assert route == "line_edit_story"


def test_content_quality_router_runs_ai_prose_after_line_edit() -> None:
    route = content_quality_router(
        {
            "error": None,
            "generation_status": "content_validated",
            "content_valid": True,
            "story_doctor_done": True,
            "line_edit_done": True,
            "ai_prose_pass_done": False,
            "quality_issues": [
                "AI prose hard: AI cliche phrase: 'in the heart of'",
            ],
        }
    )

    assert route == "ai_prose_pass"


def test_content_quality_router_waits_until_story_doctor_finishes() -> None:
    route = content_quality_router(
        {
            "error": None,
            "generation_status": "content_validated",
            "content_valid": True,
            "story_doctor_done": False,
            "line_edit_done": False,
            "ai_prose_pass_done": False,
            "quality_issues": ["Modern voice phrase: 'organic fibers' sounds modern"],
        }
    )

    assert route == "run_all_qa"


def test_revision_router_runs_adversarial_repair_after_story_doctor() -> None:
    route = revision_router(
        {
            "qa_passed": True,
            "story_doctor_done": True,
            "adversarial_repair_done": False,
            "adversarial_score": 0.81,
            "adversarial_report": {
                "issues_found": ["Page 7: echoed image repeats the dry mud simile."],
                "revision_suggestions": ["Cut the repeated simile on Page 7."],
            },
        }
    )

    assert route == "adversarial_repair"


def test_revision_router_prioritizes_adversarial_repair_after_passed_qa() -> None:
    route = revision_router(
        {
            "qa_passed": True,
            "story_doctor_done": False,
            "adversarial_repair_done": False,
            "adversarial_score": 0.81,
            "adversarial_report": {
                "issues_found": ["Page 7: echoed image repeats the dry mud simile."],
            },
        }
    )

    assert route == "adversarial_repair"


def test_page_count_distribution_summarizes_existing_memory() -> None:
    summary = _page_count_distribution(
        [
            {"page_count": 8, "story_shape": "medium adventure arc"},
            {"page_count": 8, "story_shape": "medium adventure arc"},
            {"page_count": 10, "story_shape": "wide multi-location arc"},
        ]
    )

    assert "8p=2" in summary
    assert "10p=1" in summary
    assert "Avoid clustering at 8 pages" in summary


def test_image_required_anchors_include_character_object_setting_and_action() -> None:
    page = Page(
        number=1,
        content="Maran held the yazh on the flooded river steps while rain struck the stone.",
        word_count=14,
        image_description="Maran tunes the yazh during monsoon rain.",
    )

    anchors = _image_required_anchors(
        page=page,
        outline_page={
            "scene_description": "A young musician stands on flooded river steps.",
            "key_characters": ["Maran", "Sembiyan"],
            "plot_turn": "Maran plays the yazh to guide villagers through the flood.",
            "emotional_tone": "tense and hopeful",
        },
        story_bible={
            "protagonist": {"name": "Maran", "role": "young musician"},
            "named_entities": {"main_object": "Sengotti Yazh"},
        },
        key_character_names=["Maran", "Sembiyan"],
        character_descriptions="Maran is a young musician; Sembiyan is an adult woman mentor.",
    )

    assert "Maran, Sembiyan" in anchors
    assert "Protagonist visibility: Maran" in anchors
    assert "Sengotti Yazh" in anchors
    assert "flooded river steps" in anchors
    assert "guide villagers" in anchors


def test_story_tool_report_summarizes_memory_for_prompts() -> None:
    report = _build_story_tool_report(
        grounding={
            "period_context": "Late Pandya period.",
            "material_culture": "Pearl, palm leaf, stone, cotton.",
            "settings_menu": "- pearl shore\n- temple kitchen",
            "speech_texture": "Plain respectful Tamil-flavored address.",
        },
        existing_story_briefs=["The Shell-Cutter's Whisper"],
        existing_story_memories=[
            {
                "page_count": 8,
                "protagonist_role": "pearl diver's helper",
                "main_setting": "pearl shore",
                "central_object": "chank shell",
                "conflict_engine": "false accusation",
                "resolution_mode": "public proof",
            }
        ],
        diversity_guidance="- Avoid public proof if possible.",
        page_count_distribution="- Existing page counts: 8p=1 across 1 stories.",
    )
    rendered = _format_story_tool_report(report)

    assert "empire_fact_lookup" in rendered
    assert "story_memory_search" in rendered
    assert "pearl diver" in rendered
    assert "scene momentum" in rendered


def test_character_descriptions_add_pronoun_gender_hint() -> None:
    page = Page(
        number=1,
        content=(
            "Ponni set the wax face in her lap. She held the stylus steady "
            "while Selvi mixed clay beside her."
        ),
        word_count=18,
    )

    desc = _character_descriptions_for_image(
        page,
        {"Ponni": "young helper with short black hair tied back"},
        ["Ponni"],
    )

    assert "she/her" in desc
    assert "not a boy or man" in desc


def test_qa_cache_context_keeps_story_and_optional_bible_separate() -> None:
    state = {
        "empire_id": "pandya-dynasty",
        "title": "The Sluice Stone",
        "summary": "A teen repairs a cracked sluice before the rains.",
        "target_age": 14,
        "story_bible": {"protagonist": {"name": "Valli"}},
        "pages": [
            Page(
                number=1,
                content="Valli found the cracked stone by the tank.",
                word_count=8,
            ),
            Page(number=2, content="The water rose before sunset.", word_count=5),
        ],
    }

    full_text = _qa_full_text_from_state(state)
    cached = _qa_cache_context(state, full_text=full_text, include_bible=True)
    prose_only = _qa_cache_context(state, full_text=full_text, prose_only=True)

    assert "--- PAGE 1 ---" in cached
    assert "The Sluice Stone" in cached
    assert "protagonist" in cached
    assert "Summary:" not in prose_only
    assert "STORY PAGES ONLY" in prose_only
    assert "Valli found the cracked stone" in prose_only


def test_image_prompt_repair_replaces_wrong_setting_and_gender() -> None:
    empire = Empire(
        id="pandya-dynasty",
        name="Pandya Dynasty",
        time_period="c. 600 BCE - 1345 CE",
        region="Tamil Nadu",
        overview="Known for Madurai, irrigation tanks, pearls, and temple culture.",
    )
    page = Page(
        number=9,
        content=(
            "Tamarai walked the embankment alone at night. She checked the "
            "sluice gate, touched the banyan root, and watched the overflow "
            "cut carry water toward the dark fields."
        ),
        word_count=28,
    )
    bad_prompt = (
        "Grounded Indian historical fiction book illustration. A young apprentice boy "
        "pulls a warm iron bar inside a dark workshop lit by a clay lamp, past rows of "
        "workshop benches."
    )

    repaired = _repair_image_prompt_against_page(
        prompt=bad_prompt,
        page=page,
        empire=empire,
        key_character_names=["Tamarai"],
        scene_summary="Tamarai walks the embankment and checks the sluice gate at night.",
    )

    assert "workshop" not in repaired.lower()
    assert "boy" not in repaired.lower()
    assert "Tamarai" in repaired or "Scene from Pandya Dynasty" in repaired
    assert "embankment" in repaired or "sluice" in repaired


def test_image_prompt_repair_keeps_single_drift_mention() -> None:
    """A location keyword mentioned once (likely incidental) should not discard a good prompt."""
    empire = Empire(
        id="pandya-dynasty",
        name="Pandya Dynasty",
        time_period="c. 600 BCE - 1345 CE",
        region="Tamil Nadu",
        overview="Known for Madurai, irrigation tanks, pearls, and temple culture.",
    )
    page = Page(
        number=9,
        content=(
            "Tamarai walked the embankment alone at night. She checked the "
            "sluice gate, touched the banyan root, and watched the overflow "
            "cut carry water toward the dark fields."
        ),
        word_count=28,
    )
    good_prompt = (
        "Grounded Indian historical fiction book illustration. Tamarai, a young girl, "
        "checks the sluice gate on the embankment at night, her lamp glowing far from "
        "the palace on the hill."
    )

    repaired = _repair_image_prompt_against_page(
        prompt=good_prompt,
        page=page,
        empire=empire,
        key_character_names=["Tamarai"],
        scene_summary="Tamarai walks the embankment and checks the sluice gate at night.",
    )

    assert repaired == good_prompt


def test_image_prompt_repair_discards_repeated_drift_mention() -> None:
    """A location keyword repeated (likely a real scene-drift) should discard to fallback."""
    empire = Empire(
        id="pandya-dynasty",
        name="Pandya Dynasty",
        time_period="c. 600 BCE - 1345 CE",
        region="Tamil Nadu",
        overview="Known for Madurai, irrigation tanks, pearls, and temple culture.",
    )
    page = Page(
        number=9,
        content=(
            "Tamarai walked the embankment alone at night. She checked the "
            "sluice gate, touched the banyan root, and watched the overflow "
            "cut carry water toward the dark fields."
        ),
        word_count=28,
    )
    drifted_prompt = (
        "Grounded Indian historical fiction book illustration. Tamarai stands in the "
        "royal palace courtyard, the palace guards behind her, torches lighting the "
        "palace walls."
    )

    repaired = _repair_image_prompt_against_page(
        prompt=drifted_prompt,
        page=page,
        empire=empire,
        key_character_names=["Tamarai"],
        scene_summary="Tamarai walks the embankment and checks the sluice gate at night.",
        story_bible={"named_entities": {"mentor": "Aravalli"}},
    )

    expected_fallback = _fallback_image_prompt(
        empire,
        page,
        key_character_names=["Tamarai"],
        story_bible={"named_entities": {"mentor": "Aravalli"}},
    )
    assert repaired != drifted_prompt
    assert repaired == expected_fallback
    assert "royal palace courtyard" not in repaired.lower()
    assert "Tamarai" in repaired


def test_fallback_image_prompt_includes_later_named_characters() -> None:
    empire = Empire(
        id="pandya-dynasty",
        name="Pandya Dynasty",
        time_period="c. 600 BCE - 1345 CE",
        region="Tamil Nadu",
        overview="Known for Madurai, irrigation tanks, pearls, and temple culture.",
    )
    page = Page(
        number=6,
        content=(
            "The pillar reached the second level and the rope men called the hold. "
            "Segu guided the sledge while Elilan called from below. "
            + "Stone dust filled the air. "
            * 80
            + "Kannamma stood at the foot of the portico with Aravalli beside her, "
            "watching the pillar settle into its socket."
        ),
        word_count=180,
    )

    prompt = _fallback_image_prompt(empire, page)

    assert "Kannamma" in prompt
    assert "Aravalli" in prompt
    assert "pillar" in prompt


def test_fallback_image_prompt_prefers_passed_key_character_names() -> None:
    empire = Empire(
        id="pandya-dynasty",
        name="Pandya Dynasty",
        time_period="c. 600 BCE - 1345 CE",
        region="Tamil Nadu",
        overview="Known for Madurai, irrigation tanks, pearls, and temple culture.",
    )
    page = Page(
        number=4,
        content=(
            "Straight enough. Beneath the eaves, Neela steadied the loom while "
            "Devi threaded the dye-soaked cord through the frame."
        ),
        word_count=20,
    )

    prompt = _fallback_image_prompt(empire, page, key_character_names=["Neela", "Devi"])

    assert "Neela" in prompt
    assert "Devi" in prompt
    character_hint = prompt.split("should include:", 1)[1].split(".", 1)[0]
    assert "Straight" not in character_hint
    assert "Beneath" not in character_hint


def test_fallback_image_prompt_uses_story_bible_named_entities() -> None:
    empire = Empire(
        id="pandya-dynasty",
        name="Pandya Dynasty",
        time_period="c. 600 BCE - 1345 CE",
        region="Tamil Nadu",
        overview="Known for Madurai, irrigation tanks, pearls, and temple culture.",
    )
    page = Page(
        number=4,
        content=(
            "Straight enough. Beneath the eaves, the mentor steadied the loom "
            "while the boy threaded the dye-soaked cord through the frame."
        ),
        word_count=20,
    )

    prompt = _fallback_image_prompt(
        empire,
        page,
        story_bible={"named_entities": {"mentor": "Arul", "main_object": "valampuri"}},
    )

    assert "Arul" in prompt
    assert "valampuri" not in prompt


@pytest.mark.asyncio
async def test_image_prompt_uses_configured_non_gemini_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    calls: list[str] = []

    class ImagePromptLLMClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def write_story(
            self,
            *,
            model: str,
            system_prompt: str,
            user_prompt: str,
            temperature: float,
            max_tokens: int,
            think: bool,
            response_format: str | None,
            thinking_budget: int,
            **_kwargs: Any,
        ) -> dict[str, Any]:
            calls.append(model)
            return {
                "content": (
                    "Grounded Indian historical fiction book illustration, "
                    "painterly hand-drawn style, warm muted earth tones, "
                    "soft natural light, exact page scene only, young shell "
                    "apprentice uses a crescent iron saw on a conch shell."
                ),
                "raw_response": {},
            }

    class FailingGeminiClient:
        async def generate(self, **_kwargs: Any) -> str:
            raise AssertionError("Gemini should not write GLM-configured image prompts")

    monkeypatch.setattr(nodes, "StoryLLMClient", ImagePromptLLMClient)
    settings = Settings(
        image_prompt_model="glm-5.2",
        image_prompt_temperature=0.55,
        image_prompt_max_tokens=4096,
        image_prompt_think=False,
        image_prompt_thinking_budget=0,
    )
    empire = Empire(
        id="pandya-dynasty",
        name="Pandya Dynasty",
        time_period="c. 4th century BCE - 16th century CE",
        region="South India",
        capital=["Madurai"],
        overview="Known for pearls, sea trade, and Madurai temple culture.",
        tags=["pearls", "trade"],
    )
    page = Page(
        number=1,
        content="Kannan steadied the conch while Devi drew the crescent saw across it.",
        word_count=11,
        image_description="A Pandya shell workshop.",
    )

    number, prompt = await _generate_one_image_prompt(
        page,
        empire,
        FailingGeminiClient(),
        settings,
        outline_page={
            "scene_description": "A shell workshop in Madurai.",
            "key_characters": ["Kannan", "Devi"],
            "plot_turn": "They test the conch.",
        },
        character_sheet={},
        story_bible={"named_entities": {"main_object": "crescent iron saw"}},
    )

    assert number == 1
    assert calls == ["glm-5.2"]
    assert "painterly hand-drawn style" in prompt


def test_image_visual_qa_rejects_missing_core_anchors() -> None:
    assert (
        _image_visual_qa_passes(
            {
                "overall_score": 0.9,
                "passed": True,
                "missing_anchors": ["Sengotti Yazh"],
                "role_or_gender_errors": [],
                "central_object_present": False,
                "core_action_present": True,
            },
            threshold=0.78,
        )
        is False
    )


def test_image_visual_qa_rejects_visible_text_artifacts() -> None:
    assert (
        _image_visual_qa_passes(
            {
                "overall_score": 0.9,
                "passed": True,
                "missing_anchors": [],
                "role_or_gender_errors": [],
                "central_object_present": True,
                "core_action_present": True,
                "issues": ["readable page number text appears in the corner"],
            },
            threshold=0.78,
        )
        is False
    )


def test_image_visual_qa_accepts_fun_relevant_storybook_art() -> None:
    assert (
        _image_visual_qa_passes(
            {
                "overall_score": 0.67,
                "passed": False,
                "missing_anchors": ["background market stall"],
                "role_or_gender_errors": [],
                "central_object_present": True,
                "core_action_present": True,
                "issues": ["playful simplified pose"],
            },
            threshold=0.6,
        )
        is True
    )


def test_image_visual_qa_rejects_missing_core_action() -> None:
    # A static portrait of the right characters is not the page's scene.
    assert (
        _image_visual_qa_passes(
            {
                "overall_score": 0.9,
                "passed": True,
                "missing_anchors": [],
                "role_or_gender_errors": [],
                "central_object_present": True,
                "core_action_present": False,
                "issues": [],
            },
            threshold=0.6,
        )
        is False
    )


def test_image_visual_qa_normalizes_ten_point_scores() -> None:
    assert (
        _image_visual_qa_passes(
            {
                "overall_score": 7.1,
                "passed": True,
                "missing_anchors": [],
                "role_or_gender_errors": [],
                "central_object_present": True,
                "core_action_present": True,
            },
            threshold=0.6,
        )
        is True
    )


def test_image_prompt_sanitizer_rewrites_scrolls_and_modern_clothing() -> None:
    prompt = (
        "A young helper holds paper scrolls with wooden rollers while an adult "
        "wears a collared shirt and a wristwatch."
    )

    sanitized = _sanitize_image_prompt_for_imagen(prompt).lower()

    assert "palm-leaf record bundle" in sanitized
    assert "holds paper scrolls" not in sanitized
    assert "with wooden rollers" not in sanitized
    assert "wristwatches" in sanitized
    assert "no modern shirts" in sanitized


def test_image_prompt_sanitizer_discourages_coin_columns() -> None:
    prompt = "An elder pours silver coins into the apprentices' hands."

    sanitized = _sanitize_image_prompt_for_imagen(prompt).lower()

    assert "small metal disks" in sanitized
    assert "no floating coin columns" in sanitized
    assert "no vertical streams of coins" in sanitized


def test_image_prompt_sanitizer_rewrites_belt_pouch_without_conflict() -> None:
    prompt = "An adult master pours coins from a belt pouch into Selvi's hands."

    sanitized = _sanitize_image_prompt_for_imagen(prompt).lower()

    assert "cloth money bag tucked at the waist" in sanitized
    assert "belt pouch" not in sanitized
    assert "modern belts, leather pouches" in sanitized


def test_image_repair_prompt_uses_object_fallback_for_repeated_artifacts() -> None:
    repair = _image_repair_prompt(
        "A registrar holds palm-leaf records in a council hall.",
        [
            {
                "issues": [
                    "modern collared shirt with buttons",
                    "paper scroll with wooden rollers and pseudo-lettering",
                ]
            }
        ],
        2,
    )
    anchors = _visual_qa_anchors_for_image_prompt("strict anchors", repair, 2)

    assert "close-up object-focused composition" in repair
    assert "Avoid all faces" in repair
    assert "blank surfaces" in repair
    assert "Do not require every named character" in anchors


@pytest.mark.asyncio
async def test_content_validator_accepts_story_plan_page_count_range() -> None:
    pages = [
        Page(
            number=index,
            content=" ".join(["word"] * 420),
            word_count=420,
            image_description=f"Scene {index}",
        )
        for index in range(1, 9)
    ]

    result = await content_validator(
        {
            "error": None,
            "pages": pages,
            "target_page_count": 10,
            "page_count_min": 6,
            "page_count_max": 12,
            "page_min_words": 350,
            "page_target_min_words": 500,
            "page_target_max_words": 850,
            "page_max_words": 1500,
        }
    )

    assert result["content_valid"] is True
    assert result["content_report"]["issues"] == []


@pytest.mark.asyncio
async def test_content_validator_accepts_slightly_long_complete_page() -> None:
    pages = [
        Page(
            number=1,
            content=_complete_page_with_words(1540),
            word_count=1540,
            image_description="A complete scene",
        )
    ]

    result = await content_validator(
        {
            "error": None,
            "pages": pages,
            "target_page_count": 1,
            "page_count_min": 1,
            "page_count_max": 2,
            "page_min_words": 350,
            "page_target_min_words": 500,
            "page_target_max_words": 850,
            "page_max_words": 1500,
        }
    )

    assert result["content_valid"] is True
    assert result["content_report"]["issues"] == []


def test_image_pages_are_selected_from_actual_story_length() -> None:
    pages = [
        Page(number=index, content="text", word_count=1, image_description="")
        for index in range(1, 11)
    ]

    selected = _select_image_pages(pages)

    assert [page.number for page in selected] == [1, 5, 10]


def test_story_prompts_do_not_carry_empire_specific_exceptions() -> None:
    combined = STORY_WRITER_SYSTEM + STORY_OUTLINE_PROMPT

    assert "Chola/Srivijaya" not in combined
    assert "Chola-period" not in combined
    assert "Rajaraja Chola" not in combined


def test_outline_quality_accepts_name_rationale_with_etymology() -> None:
    """Name rationale with etymology markers is accepted; the prompt already
    instructs the model not to invent false etymologies, so the check is
    redundant and was killing valid outlines."""
    outline = {
        "title": "The River Bell",
        "summary": "A story about an apprentice.",
        "story_bible": {
            "protagonist": {"name": "Arul"},
            "important_relationships": ["Arul and Meena are friends."],
            "continuity_rules": ["The bell remains central."],
            "named_entities": {"mentor": "Ilango"},
            "name_rationale": "Arul means grace and Meena derives from a fish name.",
        },
        "pages": [
            {
                "plot_turn": "A bell cracks.",
                "character_turn": "Arul listens.",
                "historical_fact_woven_in": "Bronze work was skilled labor.",
            }
        ],
    }

    issues = _outline_quality_issues(outline, page_count_min=1, page_count_max=3)

    assert not any("name_rationale" in issue for issue in issues)


def test_outline_quality_requires_uniqueness_strategy_with_existing_stories() -> None:
    outline = {
        "title": "The River Bell",
        "summary": "A potter apprentice solves a canal dispute during a festival.",
        "story_bible": {
            "protagonist": {"name": "Arul"},
            "important_relationships": ["Arul and Meena are friends."],
            "continuity_rules": ["The canal remains central."],
            "named_entities": {"mentor": "Ilango"},
            "name_rationale": "Arul and Meena are plausible Tamil names for this story.",
        },
        "pages": [
            {
                "plot_turn": "A sluice breaks.",
                "character_turn": "Arul listens.",
                "historical_fact_woven_in": "Irrigation labor shaped village life.",
            }
        ],
    }

    issues = _outline_quality_issues(
        outline,
        existing_story_briefs=[
            "The Bronze Keeper — A shipyard apprentice uses geometry to save a Chola ship."
        ],
    )

    assert any("uniqueness_strategy" in issue for issue in issues)


def test_outline_quality_rejects_repeated_premise_against_existing_stories() -> None:
    outline = {
        "title": "The Bronze Ship",
        "summary": (
            "A shipyard apprentice in a Chola port uses his father's hidden notebook "
            "and geometry to prove a royal vessel's frame will break before sailing to Kadaram."
        ),
        "story_bible": {
            "protagonist": {"name": "Sendan"},
            "important_relationships": ["Sendan and Vellai solve the ship problem."],
            "continuity_rules": ["The hidden notebook proves the ship flaw."],
            "named_entities": {"mentor": "Tirumalai", "ship": "Kadaram vessel"},
            "name_rationale": "Names are plausible Tamil names for a Chola-period story.",
            "uniqueness_strategy": "This repeats the earlier ship-design story.",
        },
        "pages": [
            {
                "plot_turn": "The ship frame fails.",
                "character_turn": "Sendan proves himself.",
                "historical_fact_woven_in": "Chola maritime trade reached Kadaram.",
            }
        ],
    }

    issues = _outline_quality_issues(
        outline,
        existing_story_briefs=[
            "The Bronze Keeper — A shipwright apprentice in Nagapattinam uses hidden notes, geometry, and a model to prove a Kadaram ship's hull will break under a bronze guardian."
        ],
    )

    assert any("too similar" in issue for issue in issues)


def test_outline_quality_rejects_repeated_story_engine_against_memory() -> None:
    outline = {
        "title": "The Pearl Measure",
        "summary": "A market runner faces a false accusation and proves the truth.",
        "story_bible": {
            "protagonist": {"name": "Kovilan"},
            "important_relationships": ["Kovilan and Nila argue, then cooperate."],
            "continuity_rules": ["The pearl basket remains central."],
            "named_entities": {"mentor": "Sathan", "main_object": "pearl basket"},
            "name_rationale": "Names are plausible Tamil-flavored names for this story.",
            "uniqueness_strategy": "This tries to differ by using a market setting.",
            "story_engine": {
                "social_world": "market tax office",
                "conflict_engine": "false accusation over missing pearls",
                "resolution_mode": "public demonstration before judges in the court",
                "authority_mode": "guild elders decide the verdict",
                "similarity_risk": "could repeat a courtroom proof story",
            },
        },
        "pages": [
            {
                "plot_turn": "The accusation lands.",
                "character_turn": "Kovilan chooses to speak.",
                "historical_fact_woven_in": "Pearl trade mattered to the coast.",
            }
        ],
    }

    issues = _outline_quality_issues(
        outline,
        existing_story_memories=[
            {
                "story_engine": {
                    "social_world": "temple dye workshop",
                    "conflict_engine": "false accusation of poison",
                    "resolution_mode": "public proof before royal judges",
                    "authority_mode": "official verdict after demonstration",
                    "similarity_risk": "courtroom demonstration",
                }
            }
        ],
    )

    assert any("public proof" in issue for issue in issues)


def test_outline_quality_rejects_famous_tamil_literary_names_for_pandya() -> None:
    empire = Empire(
        id="pandya-dynasty",
        name="Pandya Dynasty",
        time_period="c. 300 BCE - 1345 CE",
        region="South India",
        overview="A Tamil kingdom associated with Madurai and pearl trade.",
        tags=["tamil", "madurai", "pearl"],
    )
    outline = {
        "title": "The Lime Measure",
        "summary": "A child solves a workshop problem in Madurai.",
        "story_bible": {
            "protagonist": {"name": "Kovalan", "role": "workshop helper"},
            "important_relationships": ["Kovalan and Kannagi protect the family kiln."],
            "continuity_rules": ["The kiln remains central."],
            "named_entities": {"mother": "Kannagi", "main_object": "lime pot"},
            "name_rationale": "Names are Tamil-flavored.",
            "story_engine": {
                "social_world": "workshop",
                "conflict_engine": "spoiled lime",
                "resolution_mode": "family repair",
                "authority_mode": "guild elder",
                "similarity_risk": "none",
            },
        },
        "pages": [
            {
                "key_characters": ["Kovalan", "Kannagi"],
                "plot_turn": "The lime spoils.",
                "character_turn": "Kovalan listens.",
                "historical_fact_woven_in": "Madurai had craft neighborhoods.",
            }
        ],
    }

    issues = _outline_quality_issues(
        outline, empire=empire, page_count_min=1, page_count_max=3
    )

    assert any("famous regional literary" in issue for issue in issues)


def test_outline_quality_rejects_scroll_language_for_palm_leaf_records() -> None:
    outline = {
        "title": "The Faded Lineage Scrolls",
        "summary": "A scribe restores palm-leaf records in a Madurai archive.",
        "story_bible": {
            "protagonist": {"name": "Kadhali", "role": "record helper"},
            "important_relationships": ["Kadhali and Ponni preserve olai records."],
            "continuity_rules": ["The palm leaf bundle remains central."],
            "named_entities": {"main_object": "The Faded Lineage Scrolls"},
            "name_rationale": "Names are plausible Tamil-flavored names.",
            "story_engine": {
                "social_world": "archive",
                "conflict_engine": "faded palm leaf records",
                "resolution_mode": "restoration",
                "authority_mode": "scribe council",
                "similarity_risk": "none",
            },
        },
        "pages": [
            {
                "plot_turn": "The scroll is found faded.",
                "character_turn": "Kadhali slows down.",
                "historical_fact_woven_in": "Palm-leaf manuscripts were incised with a stylus.",
            }
        ],
    }

    issues = _outline_quality_issues(outline, page_count_min=1, page_count_max=3)

    assert any("palm-leaf manuscript" in issue for issue in issues)


def test_story_bible_sweep_ignores_placeholder_named_entities() -> None:
    pages = [
        Page(number=1, content="Maran tuned the yazh beside Sembiyan.", word_count=7)
    ]
    result = _story_bible_sweep(
        pages,
        {
            "named_entities": {
                "protagonist": "Maran",
                "mother": "Sembiyan",
                "captain": "None",
                "ship": "null",
            }
        },
    )

    assert result["issues"] == []


def test_clean_page_content_does_not_corrupt_normal_words() -> None:
    content = "His father demonstrated the method beside the furnace."

    cleaned = _clean_page_content(content)

    assert "demonstrated" in cleaned
    assert "dangerstrated" not in cleaned


@pytest.mark.asyncio
async def test_write_pages_retries_empty_model_content(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    EmptyThenValidStoryLLMClient.calls = 0
    monkeypatch.setattr(nodes, "StoryLLMClient", EmptyThenValidStoryLLMClient)
    empire = Empire(
        id="chola-empire",
        name="Chola Empire",
        time_period="c. 300 BCE - 1279 CE",
        region="South India",
        overview="A maritime empire of temples, ships, and bronze art.",
        tags=["maritime", "bronze", "temple"],
    )
    outline = [
        {
            "page_number": 1,
            "scene_description": "A bronze workshop beside the Kaveri.",
            "key_characters": ["Arul", "Meena"],
            "emotional_tone": "focused",
            "historical_fact_woven_in": "Chola bronze casting used lost-wax methods.",
            "character_turn": "Arul learns patience.",
            "plot_turn": "The bell mold is prepared.",
            "payoff_from_previous_hook": "Opening scene.",
        }
    ]

    result = await write_pages(
        {
            "error": None,
            "empire": empire,
            "empire_id": "chola-empire",
            "title": "The Bronze Bell",
            "summary": "Arul learns patience while casting a bell.",
            "story_bible": {
                "protagonist": {"name": "Arul"},
                "continuity_rules": ["Arul remains the apprentice."],
            },
            "outline": json.dumps(outline),
            "target_age": 14,
            "genre_tags": ["historical fiction"],
            "target_page_count": 1,
            "page_count_min": 1,
            "page_count_max": 3,
            "page_min_words": 350,
            "page_target_min_words": 500,
            "page_target_max_words": 850,
            "page_max_words": 1500,
            "story_id": "story-1",
            "subtitle": "",
            "pages": [],
            "content_valid": False,
            "content_report": {},
            "historical_score": 0.0,
            "tone_score": 0.0,
            "coherence_score": 0.0,
            "historical_report": {},
            "tone_report": {},
            "coherence_report": {},
            "qa_reports": [],
            "qa_score": 0.0,
            "qa_passed": False,
            "image_prompts": [],
            "image_qa_score": 0.0,
            "image_qa_passed": False,
            "image_qa_report": {},
            "image_urls": [],
            "revision_count": 0,
            "max_revisions": 3,
            "generation_status": "outline_done",
        }
    )

    assert result.get("error") is None
    assert [page.number for page in result["pages"]] == [1]
    assert EmptyThenValidStoryLLMClient.calls == 2


@pytest.mark.asyncio
async def test_write_pages_continues_truncated_page(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    TruncatedThenContinuationStoryLLMClient.calls = 0
    monkeypatch.setattr(
        nodes, "StoryLLMClient", TruncatedThenContinuationStoryLLMClient
    )
    empire = Empire(
        id="chola-empire",
        name="Chola Empire",
        time_period="c. 300 BCE - 1279 CE",
        region="South India",
        overview="A maritime empire of temples, ships, and bronze art.",
        tags=["maritime", "bronze", "temple"],
    )
    outline = [
        {
            "page_number": 1,
            "scene_description": "Kadaram harbor receives the repaired bronze.",
            "key_characters": ["Sendhan", "Maran"],
            "emotional_tone": "exposed",
            "historical_fact_woven_in": "Kadaram was an Indian Ocean trading port.",
            "character_turn": "Sendhan accepts judgment.",
            "plot_turn": "The statue is inspected.",
            "payoff_from_previous_hook": "Landfall answers the voyage's question.",
        }
    ]

    result = await write_pages(
        {
            "error": None,
            "empire": empire,
            "empire_id": "chola-empire",
            "title": "The Bronze Bell",
            "summary": "Sendhan carries a repaired bronze across the sea.",
            "story_bible": {
                "protagonist": {"name": "Sendhan"},
                "continuity_rules": ["Sendhan guards the bronze."],
            },
            "outline": json.dumps(outline),
            "target_age": 14,
            "genre_tags": ["historical fiction"],
            "target_page_count": None,
            "page_count_min": 1,
            "page_count_max": 3,
            "page_min_words": 350,
            "page_target_min_words": 500,
            "page_target_max_words": 850,
            "page_max_words": 1500,
            "story_id": "story-1",
            "subtitle": "",
            "pages": [],
            "content_valid": False,
            "content_report": {},
            "historical_score": 0.0,
            "tone_score": 0.0,
            "coherence_score": 0.0,
            "historical_report": {},
            "tone_report": {},
            "coherence_report": {},
            "qa_reports": [],
            "qa_score": 0.0,
            "qa_passed": False,
            "image_prompts": [],
            "image_qa_score": 0.0,
            "image_qa_passed": False,
            "image_qa_report": {},
            "image_urls": [],
            "revision_count": 0,
            "max_revisions": 3,
            "generation_status": "outline_done",
        }
    )

    assert result.get("error") is None
    assert len(result["pages"]) == 1
    assert "It holds" in result["pages"][0].content
    assert TruncatedThenContinuationStoryLLMClient.calls == 2


@pytest.mark.asyncio
async def test_adversarial_editor_qa_preserves_prior_score_on_parse_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class ProseOnlyGeminiClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def chat(self, **_kwargs: Any) -> dict[str, Any]:
            return {
                "message": {
                    "content": "This editor response is plain prose, not JSON at all."
                }
            }

    async def fast_sleep(*_args: Any, **_kwargs: Any) -> None:
        return None

    monkeypatch.setattr(nodes, "GeminiClient", ProseOnlyGeminiClient)
    monkeypatch.setattr(nodes.asyncio, "sleep", fast_sleep)
    # Pin the adversarial judge back to a Gemini id so this test exercises the
    # ProseOnlyGeminiClient fake above instead of making a real Ollama/Kimi
    # network call now that adversarial_qa_model defaults to a non-Gemini id.
    monkeypatch.setattr(
        nodes, "get_settings", lambda: Settings(adversarial_qa_model="gemini-3.5-flash")
    )

    state: dict[str, Any] = {
        "title": "The Bronze Bell",
        "target_age": 14,
        "pages": [
            Page(number=1, content="Arul steadied the wax model in the workshop."),
        ],
        "adversarial_score": 0.91,
    }

    result = await adversarial_editor_qa(state)

    assert result["adversarial_report"]["adversarial_unavailable"] is True
    assert result["adversarial_score"] == 0.91


@pytest.mark.asyncio
async def test_generate_story_memory_adds_fingerprint_and_embedding(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class FakeMemoryGeminiClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def generate(self, **_kwargs: Any) -> str:
            return json.dumps(
                {
                    "protagonist_role": "Bronze Apprentice",
                    "plot_summary": "Arul races to save the temple bell.",
                    "story_engine": {
                        "conflict_engine": "False accusation over a missing mold",
                        "resolution_mode": "Public proof before the elders",
                    },
                }
            )

        async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
            return [[0.1, 0.2, 0.3] for _ in texts]

    monkeypatch.setattr(nodes, "GeminiClient", FakeMemoryGeminiClient)

    empire = Empire(
        id="chola-empire",
        name="Chola Empire",
        time_period="c. 300 BCE - 1279 CE",
        region="South India",
        overview="A maritime empire of temples, ships, and bronze art.",
        tags=["maritime", "bronze", "temple"],
    )
    state: dict[str, Any] = {
        "story_memory": {},
        "empire": empire,
        "empire_id": "chola-empire",
        "title": "The Bronze Bell",
        "subtitle": "A Chola tale of courage",
        "summary": "Arul learns patience while casting a bell.",
        "story_bible": {},
        "pages": [
            Page(number=1, content="Arul steadied the wax model in the workshop.")
        ],
        "target_age": 14,
        "qa_score": 0.9,
        "generation_status": "published",
    }

    memory = await _generate_story_memory(state)

    assert memory["fingerprint"] == (
        "bronze apprentice|false accusation over a missing mold|public proof before the elders"
    )
    assert memory["embedding"] == [0.1, 0.2, 0.3]


@pytest.mark.asyncio
async def test_generate_story_memory_embedding_failure_sets_empty_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class EmbedFailsGeminiClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def generate(self, **_kwargs: Any) -> str:
            return json.dumps({"protagonist_role": "Bronze Apprentice"})

        async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
            raise RuntimeError("embedding service unavailable")

    monkeypatch.setattr(nodes, "GeminiClient", EmbedFailsGeminiClient)

    empire = Empire(
        id="chola-empire",
        name="Chola Empire",
        time_period="c. 300 BCE - 1279 CE",
        region="South India",
        overview="A maritime empire of temples, ships, and bronze art.",
        tags=["maritime", "bronze", "temple"],
    )
    state: dict[str, Any] = {
        "story_memory": {},
        "empire": empire,
        "empire_id": "chola-empire",
        "title": "The Bronze Bell",
        "subtitle": "A Chola tale of courage",
        "summary": "Arul learns patience while casting a bell.",
        "story_bible": {},
        "pages": [
            Page(number=1, content="Arul steadied the wax model in the workshop.")
        ],
        "target_age": 14,
        "qa_score": 0.9,
        "generation_status": "published",
    }

    memory = await _generate_story_memory(state)

    assert memory["embedding"] == []
    assert "fingerprint" in memory


@pytest.mark.asyncio
async def test_story_generator_runs_full_pipeline_with_mocked_services(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    PipelineFirestore.saved_story = None
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setattr(nodes, "FirestoreService", PipelineFirestore)
    monkeypatch.setattr(nodes, "StoryLLMClient", FakeStoryLLMClient)
    monkeypatch.setattr(nodes, "OllamaClient", FakeOllamaClient)
    monkeypatch.setattr(nodes, "GeminiClient", FakeGeminiClient)
    monkeypatch.setattr(nodes, "ImagenClient", FakeImagenClient)
    monkeypatch.setattr(nodes, "StorageService", FakeStorageService)

    result = await StoryGenerator().generate("chola-empire", target_age=14)

    assert result["generation_status"] in ("completed", "published")
    assert result["qa_passed"] is True
    assert result["image_qa_passed"] is True
    assert len(result["pages"]) == 10
    assert [page.image_url for page in result["pages"] if page.image_url]
    assert PipelineFirestore.saved_story is not None
    assert PipelineFirestore.saved_story.generation_status == "published"
    saved_agent_names = [
        report.agent_name for report in PipelineFirestore.saved_story.qa_reports
    ]
    assert len(saved_agent_names) == len(set(saved_agent_names))


# ---------------------------------------------------------------------------
# F2 — deduplicate persisted QA reports
# ---------------------------------------------------------------------------


def test_dedupe_qa_reports_latest_keeps_last_per_agent_and_order() -> None:
    first_cycle = [
        {"agent_name": "Historical QA", "score": 0.70},
        {"agent_name": "Tone QA", "score": 0.71},
        {"agent_name": "Coherence QA", "score": 0.72},
        {"agent_name": "Continuity QA", "score": 0.73},
        {"agent_name": "Literary QA", "score": 0.74},
        {"agent_name": "Adversarial Editor", "score": 0.75},
    ]
    second_cycle = [
        {"agent_name": "Historical QA", "score": 0.90},
        {"agent_name": "Tone QA", "score": 0.91},
        {"agent_name": "Coherence QA", "score": 0.92},
        {"agent_name": "Continuity QA", "score": 0.93},
        {"agent_name": "Literary QA", "score": 0.94},
        {"agent_name": "Adversarial Editor", "score": 0.95},
    ]

    deduped = _dedupe_qa_reports_latest(first_cycle + second_cycle)

    assert len(deduped) == 6
    assert [report["agent_name"] for report in deduped] == [
        "Historical QA",
        "Tone QA",
        "Coherence QA",
        "Continuity QA",
        "Literary QA",
        "Adversarial Editor",
    ]
    assert [report["score"] for report in deduped] == [
        0.90,
        0.91,
        0.92,
        0.93,
        0.94,
        0.95,
    ]


@pytest.mark.asyncio
async def test_save_story_persists_deduped_qa_reports(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class SaveStoryMemoryGeminiClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def generate(self, **_kwargs: Any) -> str:
            return json.dumps({"protagonist_role": "Apprentice"})

        async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
            return [[0.1, 0.2] for _ in texts]

    class NoOpLineEditClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def write_story(self, *_args: Any, **_kwargs: Any) -> dict[str, Any]:
            return {"content": "", "raw_response": {}}

    PipelineFirestore.saved_story = None
    monkeypatch.setattr(nodes, "FirestoreService", PipelineFirestore)
    monkeypatch.setattr(nodes, "GeminiClient", SaveStoryMemoryGeminiClient)
    monkeypatch.setattr(nodes, "StoryLLMClient", NoOpLineEditClient)

    def qa_cycle(score: float) -> list[dict[str, Any]]:
        return [
            {"agent_name": "Historical QA", "score": score, "passed": True},
            {"agent_name": "Tone QA", "score": score, "passed": True},
            {"agent_name": "Coherence QA", "score": score, "passed": True},
            {"agent_name": "Continuity QA", "score": score, "passed": True},
            {"agent_name": "Literary QA", "score": score, "passed": True},
            {"agent_name": "Adversarial Editor", "score": score, "passed": True},
        ]

    page = Page(
        number=1, content="Arul steadied the wax model by the river.", word_count=8
    )
    state: dict[str, Any] = {
        "empire_id": "chola-empire",
        "empire": None,
        "story_id": "story-dedupe",
        "title": "The Bronze Bell",
        "subtitle": "",
        "summary": "",
        "genre_tags": [],
        "target_age": 14,
        "pages": [page],
        "qa_reports": qa_cycle(0.70) + qa_cycle(0.91),
        "qa_score": 0.9,
        "revision_count": 1,
        "story_bible": {},
        "generation_status": "revision",
    }

    result = await save_story(state)

    assert result["generation_status"] == "published"
    saved = PipelineFirestore.saved_story
    assert saved is not None
    assert len(saved.qa_reports) == 6
    assert [report.agent_name for report in saved.qa_reports] == [
        "Historical QA",
        "Tone QA",
        "Coherence QA",
        "Continuity QA",
        "Literary QA",
        "Adversarial Editor",
    ]
    assert all(report.score == 0.91 for report in saved.qa_reports)


# ---------------------------------------------------------------------------
# F3 — banned-word enforcement
# ---------------------------------------------------------------------------


def test_banned_phrase_hits_finds_case_insensitive_matches() -> None:
    text = (
        "The workshop was Bustling, and, Moreover, a rich tapestry of sound filled it."
    )

    hits = _banned_phrase_hits(text)

    assert "bustling" in hits
    assert "moreover" in hits
    assert "tapestry" in hits


def test_banned_phrase_hits_returns_empty_for_clean_text() -> None:
    text = "Arul steadied the wax model while Meena watched the fire."

    assert _banned_phrase_hits(text) == []


def test_line_edit_trigger_issues_triggers_on_single_banned_phrase() -> None:
    trigger = _line_edit_trigger_issues(
        {
            "quality_issues": ["Banned AI phrase found: 'moreover'"],
            "content_report": {},
        }
    )

    assert trigger == ["Banned AI phrase found: 'moreover'"]


@pytest.mark.asyncio
async def test_save_story_replaces_page_with_clean_banned_phrase_rewrite(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class SaveStoryMemoryGeminiClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def generate(self, **_kwargs: Any) -> str:
            return json.dumps({"protagonist_role": "Apprentice"})

        async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
            return [[0.1, 0.2] for _ in texts]

    class CleanBannedPhraseRewriteClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def write_story(self, *_args: Any, **_kwargs: Any) -> dict[str, Any]:
            return {
                "content": "The bell rang steady. The workshop stayed quiet through the morning light.",
                "raw_response": {},
            }

    PipelineFirestore.saved_story = None
    monkeypatch.setattr(nodes, "FirestoreService", PipelineFirestore)
    monkeypatch.setattr(nodes, "GeminiClient", SaveStoryMemoryGeminiClient)
    monkeypatch.setattr(nodes, "StoryLLMClient", CleanBannedPhraseRewriteClient)

    original = (
        "The bell rang. Moreover, the workshop was quiet that morning under the sun."
    )
    page = Page(
        number=1,
        content=original,
        word_count=len(original.split()),
        image_url="https://example.com/1.png",
        image_placement="full-bleed",
    )
    state: dict[str, Any] = {
        "empire_id": "chola-empire",
        "empire": None,
        "story_id": "story-clean-rewrite",
        "title": "The Bronze Bell",
        "subtitle": "",
        "summary": "",
        "genre_tags": [],
        "target_age": 14,
        "pages": [page],
        "qa_reports": [],
        "qa_score": 0.9,
        "revision_count": 0,
        "story_bible": {},
        "generation_status": "revision",
    }

    result = await save_story(state)

    assert result["generation_status"] == "published"
    saved = PipelineFirestore.saved_story
    assert saved is not None
    assert saved.pages[0].content == (
        "The bell rang steady. The workshop stayed quiet through the morning light."
    )
    assert "moreover" not in saved.pages[0].content.lower()
    assert saved.pages[0].image_url == "https://example.com/1.png"
    assert saved.pages[0].image_placement == "full-bleed"


@pytest.mark.asyncio
async def test_save_story_keeps_original_when_rewrite_still_has_banned_phrase(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class SaveStoryMemoryGeminiClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def generate(self, **_kwargs: Any) -> str:
            return json.dumps({"protagonist_role": "Apprentice"})

        async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
            return [[0.1, 0.2] for _ in texts]

    class DirtyBannedPhraseRewriteClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def write_story(self, *_args: Any, **_kwargs: Any) -> dict[str, Any]:
            return {
                "content": "The bell rang. Moreover, the workshop stayed quiet through the morning.",
                "raw_response": {},
            }

    PipelineFirestore.saved_story = None
    monkeypatch.setattr(nodes, "FirestoreService", PipelineFirestore)
    monkeypatch.setattr(nodes, "GeminiClient", SaveStoryMemoryGeminiClient)
    monkeypatch.setattr(nodes, "StoryLLMClient", DirtyBannedPhraseRewriteClient)

    original = (
        "The bell rang. Moreover, the workshop was quiet that morning under the sun."
    )
    page = Page(number=1, content=original, word_count=len(original.split()))
    state: dict[str, Any] = {
        "empire_id": "chola-empire",
        "empire": None,
        "story_id": "story-dirty-rewrite",
        "title": "The Bronze Bell",
        "subtitle": "",
        "summary": "",
        "genre_tags": [],
        "target_age": 14,
        "pages": [page],
        "qa_reports": [],
        "qa_score": 0.9,
        "revision_count": 0,
        "story_bible": {},
        "generation_status": "revision",
    }

    result = await save_story(state)

    assert result["generation_status"] == "published"
    saved = PipelineFirestore.saved_story
    assert saved is not None
    assert saved.pages[0].content == original


# ---------------------------------------------------------------------------
# F4 — honor per-page pacing from the outline
# ---------------------------------------------------------------------------


def test_pacing_bounds_returns_config_bounds_for_each_tag() -> None:
    settings = Settings()

    assert _pacing_bounds("brief", settings) == (
        settings.page_pacing_brief_min_words,
        settings.page_pacing_brief_max_words,
    )
    assert _pacing_bounds("EXPANSIVE", settings) == (
        settings.page_pacing_expansive_min_words,
        settings.page_pacing_expansive_max_words,
    )
    assert _pacing_bounds("standard", settings) == (
        settings.page_pacing_standard_min_words,
        settings.page_pacing_standard_max_words,
    )
    assert _pacing_bounds("some-unknown-tag", settings) == (
        settings.page_pacing_standard_min_words,
        settings.page_pacing_standard_max_words,
    )
    assert _pacing_bounds(None, settings) == (
        settings.page_pacing_standard_min_words,
        settings.page_pacing_standard_max_words,
    )


def test_page_pacing_bounds_map_keys_by_page_number_and_falls_back_to_index() -> None:
    settings = Settings()
    outline_pages = [
        {"page_number": 1, "pacing": "brief"},
        {"pacing": "expansive"},  # missing page_number -> falls back to index + 1 = 2
        {"page_number": 5, "pacing": "standard"},
    ]

    bounds = _page_pacing_bounds_map(outline_pages, settings)

    assert bounds[1] == (
        settings.page_pacing_brief_min_words,
        settings.page_pacing_brief_max_words,
    )
    assert bounds[2] == (
        settings.page_pacing_expansive_min_words,
        settings.page_pacing_expansive_max_words,
    )
    assert bounds[5] == (
        settings.page_pacing_standard_min_words,
        settings.page_pacing_standard_max_words,
    )


@pytest.mark.asyncio
async def test_content_validator_uses_brief_pacing_bounds_over_global_min() -> None:
    outline = [
        {"page_number": 1, "pacing": "brief", "scene_description": "A quick turn."}
    ]
    pages = [
        Page(
            number=1,
            content=_complete_page_with_words(400),
            word_count=400,
            image_description="A quick turn",
        )
    ]

    result = await content_validator(
        {
            "error": None,
            "pages": pages,
            "outline": json.dumps(outline),
            "target_page_count": 1,
            "page_count_min": 1,
            "page_count_max": 2,
            # The global min (500) would fail a 400-word page; the outline's
            # "brief" pacing bounds (350-550 by default) must take priority.
            "page_min_words": 500,
            "page_target_min_words": 500,
            "page_target_max_words": 850,
            "page_max_words": 1500,
        }
    )

    assert result["content_valid"] is True
    assert result["content_report"]["issues"] == []


# ---------------------------------------------------------------------------
# D1 — QA weights/gates from config + adversarial gate
# ---------------------------------------------------------------------------


def _passing_qa_state(**overrides: Any) -> dict[str, Any]:
    state: dict[str, Any] = {
        "historical_score": 0.95,
        "tone_score": 0.95,
        "coherence_score": 0.95,
        "continuity_score": 0.95,
        "literary_score": 0.95,
        "historical_report": {"passed": True},
        "tone_report": {"passed": True},
        "coherence_report": {"passed": True},
        "continuity_report": {"passed": True},
        "literary_report": {"passed": True},
        "adversarial_report": {},
        "adversarial_score": 0.0,
    }
    state.update(overrides)
    return state


@pytest.mark.asyncio
async def test_qa_aggregator_overridden_gate_causes_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    monkeypatch.setattr(
        nodes, "get_settings", lambda: Settings(qa_gate_historical=0.99)
    )

    result = await qa_aggregator(_passing_qa_state(historical_score=0.85))

    assert result["qa_passed"] is False


@pytest.mark.asyncio
async def test_qa_aggregator_overridden_gate_allows_pass(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: Settings(qa_gate_historical=0.50, qa_gate_weighted=0.50),
    )

    result = await qa_aggregator(_passing_qa_state(historical_score=0.55))

    assert result["qa_passed"] is True


@pytest.mark.asyncio
async def test_qa_aggregator_flags_adversarial_only_failure() -> None:
    result = await qa_aggregator(
        _passing_qa_state(
            adversarial_report={"passed": False, "issues": ["explained beats"]},
            adversarial_score=0.72,
        )
    )

    assert result["qa_passed"] is False
    assert result["qa_adversarial_only_failure"] is True


@pytest.mark.asyncio
async def test_qa_aggregator_core_failure_is_not_adversarial_only() -> None:
    result = await qa_aggregator(
        _passing_qa_state(
            historical_score=0.50,
            adversarial_report={"passed": False},
            adversarial_score=0.72,
        )
    )

    assert result["qa_passed"] is False
    assert result["qa_adversarial_only_failure"] is False


def test_revision_router_adversarial_only_failure_routes_to_repair() -> None:
    route = revision_router(
        {
            "qa_passed": False,
            "qa_adversarial_only_failure": True,
            "adversarial_score": 0.72,
            "adversarial_repair_done": False,
            "revision_count": 0,
            "max_revisions": 3,
        }
    )

    assert route == "adversarial_repair"


def test_revision_router_adversarial_only_failure_waived_after_repair() -> None:
    route = revision_router(
        {
            "qa_passed": False,
            "qa_adversarial_only_failure": True,
            "adversarial_score": 0.74,
            "adversarial_repair_done": True,
            "story_doctor_done": True,
            "revision_count": 1,
            "max_revisions": 3,
        }
    )

    assert route == "generate_image_prompts"


@pytest.mark.asyncio
async def test_qa_aggregator_adversarial_guard_empty_report_still_passes() -> None:
    result = await qa_aggregator(
        _passing_qa_state(adversarial_report={}, adversarial_score=0.0)
    )

    assert result["qa_passed"] is True


@pytest.mark.asyncio
async def test_qa_aggregator_adversarial_guard_unavailable_flag_still_passes() -> None:
    result = await qa_aggregator(
        _passing_qa_state(
            adversarial_report={"adversarial_unavailable": True},
            adversarial_score=0.0,
        )
    )

    assert result["qa_passed"] is True


@pytest.mark.asyncio
async def test_qa_aggregator_adversarial_guard_available_low_score_fails() -> None:
    result = await qa_aggregator(
        _passing_qa_state(
            adversarial_report={"overall_score": 0.70, "issues_found": ["Page 1: tic"]},
            adversarial_score=0.70,
        )
    )

    assert result["qa_passed"] is False


@pytest.mark.asyncio
async def test_qa_aggregator_adversarial_guard_available_high_score_passes() -> None:
    result = await qa_aggregator(
        _passing_qa_state(
            adversarial_report={"overall_score": 0.90, "issues_found": []},
            adversarial_score=0.90,
        )
    )

    assert result["qa_passed"] is True


# ---------------------------------------------------------------------------
# D2 — Literary QA / Adversarial Editor routed to a cross-family judge model
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_literary_qa_routes_to_non_gemini_judge_and_skips_gemini_cache(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class CapturingStoryLLMClient:
        calls: list[dict[str, Any]] = []

        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def write_story(
            self,
            system_prompt: str,
            user_prompt: str,
            model: str | None = None,
            **_kwargs: Any,
        ) -> dict[str, Any]:
            CapturingStoryLLMClient.calls.append(
                {
                    "model": model,
                    "system_prompt": system_prompt,
                    "user_prompt": user_prompt,
                }
            )
            payload = {
                "overall_score": 0.93,
                "passed": True,
                "category_scores": {},
                "issues_found": [],
                "revision_suggestions": [],
            }
            return {"content": json.dumps(payload), "raw_response": {}}

    class UnreachableGeminiClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def generate(self, **_kwargs: Any) -> str:
            raise AssertionError(
                "Gemini must not be called for a non-Gemini judge model"
            )

    CapturingStoryLLMClient.calls = []
    monkeypatch.setattr(nodes, "StoryLLMClient", CapturingStoryLLMClient)
    monkeypatch.setattr(nodes, "GeminiClient", UnreachableGeminiClient)

    state: dict[str, Any] = {
        "empire_id": "chola-empire",
        "title": "The Bronze Bell",
        "target_age": 14,
        "pages": [
            Page(
                number=1,
                content="Arul steadied the wax model in the workshop by the Kaveri.",
            ),
        ],
    }

    result = await literary_qa(state)

    assert result["literary_score"] == 0.93
    assert len(CapturingStoryLLMClient.calls) == 1
    call = CapturingStoryLLMClient.calls[0]
    assert call["model"] == "kimi-k2.6:cloud"
    # Non-Gemini judge must get the real story text, not the Gemini-cache stub.
    assert (
        "Arul steadied the wax model in the workshop by the Kaveri."
        in call["user_prompt"]
    )
    assert "cached QA context" not in call["user_prompt"]


@pytest.mark.asyncio
async def test_historical_qa_still_uses_default_qa_model_and_gemini_cache(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class CapturingGeminiClient:
        calls: list[dict[str, Any]] = []

        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def generate(
            self,
            *,
            model: str | None = None,
            system_prompt: str = "",
            user_prompt: str = "",
            **_kwargs: Any,
        ) -> str:
            CapturingGeminiClient.calls.append(
                {"model": model, "user_prompt": user_prompt}
            )
            return json.dumps(
                {
                    "overall_score": 0.93,
                    "passed": True,
                    "categories": {},
                    "revision_suggestions": [],
                }
            )

    CapturingGeminiClient.calls = []
    monkeypatch.setattr(nodes, "GeminiClient", CapturingGeminiClient)

    state: dict[str, Any] = {
        "empire_id": "chola-empire",
        "title": "The Bronze Bell",
        "target_age": 14,
        "pages": [
            Page(
                number=1,
                content="Arul steadied the wax model in the workshop by the Kaveri.",
            ),
        ],
    }

    result = await historical_qa(state)

    assert result["historical_score"] == 0.93
    assert len(CapturingGeminiClient.calls) == 1
    call = CapturingGeminiClient.calls[0]
    assert call["model"] == "gemini-3.5-flash"
    assert "cached QA context" in call["user_prompt"]


@pytest.mark.asyncio
async def test_qa_aggregator_records_per_agent_model_provenance() -> None:
    result = await qa_aggregator(_passing_qa_state())

    reports_by_agent = {report["agent_name"]: report for report in result["qa_reports"]}
    assert reports_by_agent["Literary QA"]["model"] == "kimi-k2.6:cloud"
    assert reports_by_agent["Adversarial Editor"]["model"] == "kimi-k2.6:cloud"
    assert reports_by_agent["Historical QA"]["model"] == "gemini-3.5-flash"
    assert reports_by_agent["Tone QA"]["model"] == "gemini-3.5-flash"
    assert reports_by_agent["Coherence QA"]["model"] == "gemini-3.5-flash"
    assert reports_by_agent["Continuity QA"]["model"] == "gemini-3.5-flash"


# ---------------------------------------------------------------------------
# Task C — premise-directive plumbing
# ---------------------------------------------------------------------------


def _sample_directive(**overrides: Any) -> dict[str, Any]:
    directive: dict[str, Any] = {
        "id": "catalog-entry-1",
        "empire_id": "chola-empire",
        "title": "Bronze Promises by the Kaveri",
        "subtitle": "A tale of trust and craft",
        "blurb": (
            "When a crack threatens the workshop's biggest commission, an "
            "apprentice must choose honesty over hiding the truth."
        ),
        "premise": {
            "protagonist": {
                "name": "Kani",
                "age": 13,
                "role": "bronze apprentice",
                "want": "to finish the commission",
                "fear": "losing her mentor's trust",
                "flaw": "acts before asking",
            }
        },
        "story_engine": {
            "social_world": "a riverside bronze workshop",
            "conflict_engine": "a disputed commission deadline",
            "resolution_mode": (
                "a private apology and repaired trust between mentor and apprentice"
            ),
            "authority_mode": "informal workshop hierarchy",
            "narrative_shape": "linear",
            "narration_style": "close third person",
            "ending_register": "quiet and private",
            "emotional_core": "trust repaired through honesty",
            "title_shape": "other",
        },
        "cost_of_victory": (
            "Kani must admit the mistake openly to her mentor, losing her "
            "image of perfection."
        ),
        "distinctive_image_seed": "a cracked wax model glowing in furnace light",
        "fingerprint": "bronze-apprentice-workshop-trust",
        "embedding": [],
        "directive_attempts": 0,
        "status": "generating",
    }
    directive.update(overrides)
    return directive


_DIRECTIVE_COMPLIANT_OUTLINE: dict[str, Any] = {
    "title": "Bronze Promises by the Kaveri",
    "subtitle": "A tale of trust and craft",
    "summary": (
        "An apprentice and her mentor navigate a dispute over a bronze commission."
    ),
    "story_bible": {
        "protagonist": {
            "name": "Kani",
            "age": 13,
            "role": "bronze apprentice",
            "want": "to finish the commission",
            "fear": "losing her mentor's trust",
            "flaw": "acts before asking",
        },
        "important_relationships": ["Kani and her mentor Sella work side by side."],
        "continuity_rules": ["Kani remains the apprentice protagonist."],
        "named_entities": {"mentor": "Sella"},
        "name_rationale": "Kani and Sella are plausible Tamil names for this story.",
        "female_character_agency": "Kani drives every major decision in the workshop.",
        "story_engine": {
            "social_world": "a riverside bronze workshop",
            "conflict_engine": "a disputed commission deadline",
            "resolution_mode": (
                "a private apology and repaired trust between mentor and apprentice"
            ),
            "authority_mode": "informal workshop hierarchy",
            "similarity_risk": "low",
        },
    },
    "pages": [
        {
            "page_number": 1,
            "scene_description": "Kani carries clay across the workshop yard at dawn.",
            "key_characters": ["Kani", "Sella"],
            "emotional_tone": "hopeful",
            "historical_fact_woven_in": "Chola bronze casting used the lost-wax method.",
            "character_turn": "Kani rushes ahead without listening.",
            "plot_turn": "The wax model cracks before the pour.",
            "what_could_go_wrong": "The commission could miss its deadline.",
        },
        {
            "page_number": 2,
            "scene_description": (
                "Kani refuses to hide the crack and tells Sella the truth by the furnace."
            ),
            "key_characters": ["Kani", "Sella"],
            "emotional_tone": "relieved",
            "historical_fact_woven_in": "Apprentices learned honesty was part of the craft.",
            "character_turn": "Kani learns to speak up before acting.",
            "plot_turn": "Kani resists the urge to cover the mistake and admits it instead.",
            "payoff_from_previous_hook": "The crack from page one is repaired quietly between them.",
            "what_could_go_wrong": "Sella could lose faith in her.",
        },
    ],
}


def _directive_empire() -> Empire:
    return Empire(
        id="chola-empire",
        name="Chola Empire",
        time_period="c. 300 BCE - 1279 CE",
        region="South India",
        overview="A maritime empire of temples, ships, and bronze art.",
        tags=["maritime", "bronze", "temple"],
    )


def _directive_outline_state(
    directive: dict[str, Any], **overrides: Any
) -> dict[str, Any]:
    state: dict[str, Any] = {
        "empire": _directive_empire(),
        "empire_id": "chola-empire",
        "target_age": 14,
        "genre_tags": ["historical fiction"],
        "page_count_min": 1,
        "page_count_max": 5,
        "existing_story_briefs": [],
        "existing_story_memories": [],
        "premise_directive": directive,
    }
    state.update(overrides)
    return state


class DirectiveStoryLLMClient:
    """Captures outline-writer prompts/tools and always echoes a compliant outline."""

    prompts: list[str] = []
    tools_seen: list[Any] = []

    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        pass

    async def write_story(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
        think: bool = True,
        response_format: str | None = "json",
        tools: Any = None,
        **_kwargs: Any,
    ) -> dict[str, Any]:
        DirectiveStoryLLMClient.prompts.append(user_prompt)
        DirectiveStoryLLMClient.tools_seen.append(tools)
        return {"content": json.dumps(_DIRECTIVE_COMPLIANT_OUTLINE), "raw_response": {}}


class DirectiveGeminiClient:
    """Review agents always pass; embed() returns a fixed non-colliding vector."""

    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        pass

    async def generate(self, **_kwargs: Any) -> str:
        return json.dumps(
            {
                "overall_score": 0.95,
                "passed": True,
                "issues": [],
                "required_changes": [],
            }
        )

    async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
        return [[0.0, 0.0] for _ in texts]


class EmptyCatalogFirestore:
    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        pass

    async def list_catalog_entries(
        self, *, limit: int = 200, **_kwargs: Any
    ) -> list[dict[str, Any]]:
        return []


def test_premise_directive_prompt_renders_all_fields() -> None:
    prompt = _premise_directive_prompt(_sample_directive())

    assert (
        "A COMMISSIONED PREMISE HAS BEEN ASSIGNED TO THIS STORY. It is binding."
        in prompt
    )
    assert "Title: Bronze Promises by the Kaveri" in prompt
    assert "Subtitle: A tale of trust and craft" in prompt
    assert "Protagonist: Kani, age 13, bronze apprentice." in prompt
    assert "  Wants: to finish the commission" in prompt
    assert "  Social world: a riverside bronze workshop" in prompt
    assert (
        "  Resolution mode: a private apology and repaired trust between mentor and apprentice"
        in prompt
    )
    assert "Cost of victory:" in prompt
    assert (
        "The protagonist must genuinely lose this. Do not soften it into a win."
        in prompt
    )
    assert "Distinctive image: a cracked wax model glowing in furnace light" in prompt
    assert "Stage this image at a load-bearing moment of the story." in prompt


def test_premise_directive_prompt_omits_loss_sentence_when_cost_of_victory_missing() -> (
    None
):
    prompt = _premise_directive_prompt(_sample_directive(cost_of_victory=None))

    assert "Cost of victory:" not in prompt
    assert "must genuinely lose this" not in prompt
    # Distinctive image block is independent and should still render.
    assert "Distinctive image:" in prompt


def test_premise_directive_prompt_omits_image_lines_when_seed_empty() -> None:
    prompt = _premise_directive_prompt(_sample_directive(distinctive_image_seed=""))

    assert "Distinctive image:" not in prompt
    assert "Stage this image at a load-bearing moment" not in prompt
    # Cost-of-victory block is independent and should still render.
    assert "Cost of victory:" in prompt


@pytest.mark.asyncio
async def test_generate_outline_with_directive_binds_premise_and_skips_native_tools(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    DirectiveStoryLLMClient.prompts = []
    DirectiveStoryLLMClient.tools_seen = []
    monkeypatch.setattr(nodes, "StoryLLMClient", DirectiveStoryLLMClient)
    monkeypatch.setattr(nodes, "GeminiClient", DirectiveGeminiClient)
    monkeypatch.setattr(nodes, "FirestoreService", EmptyCatalogFirestore)

    directive = _sample_directive()
    state = _directive_outline_state(directive)

    result = await generate_outline(state)

    assert result["generation_status"] == "generating"
    assert result["title"] == "Bronze Promises by the Kaveri"
    assert result["summary"] == (
        "An apprentice and her mentor navigate a dispute over a bronze commission."
    )
    assert DirectiveStoryLLMClient.prompts, "expected at least one outline-writer call"
    first_prompt = DirectiveStoryLLMClient.prompts[0]
    assert "A COMMISSIONED PREMISE HAS BEEN ASSIGNED TO THIS STORY" in first_prompt
    assert "(no existing stories)" not in first_prompt
    # Native Gemini tools must never be offered when a premise is bound.
    assert all(tools is None for tools in DirectiveStoryLLMClient.tools_seen)


@pytest.mark.asyncio
async def test_generate_outline_directive_repair_prompt_inherits_directive_block(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    flawed_outline = json.loads(json.dumps(_DIRECTIVE_COMPLIANT_OUTLINE))
    del flawed_outline["story_bible"]["story_engine"]

    class RepairCapturingStoryLLMClient:
        prompts: list[str] = []
        call_count = 0

        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def write_story(
            self,
            system_prompt: str,
            user_prompt: str,
            **_kwargs: Any,
        ) -> dict[str, Any]:
            RepairCapturingStoryLLMClient.prompts.append(user_prompt)
            RepairCapturingStoryLLMClient.call_count += 1
            body = (
                flawed_outline
                if RepairCapturingStoryLLMClient.call_count == 1
                else _DIRECTIVE_COMPLIANT_OUTLINE
            )
            return {"content": json.dumps(body), "raw_response": {}}

    RepairCapturingStoryLLMClient.prompts = []
    RepairCapturingStoryLLMClient.call_count = 0
    monkeypatch.setattr(nodes, "StoryLLMClient", RepairCapturingStoryLLMClient)
    monkeypatch.setattr(nodes, "GeminiClient", DirectiveGeminiClient)
    monkeypatch.setattr(nodes, "FirestoreService", EmptyCatalogFirestore)

    directive = _sample_directive()
    state = _directive_outline_state(directive)

    result = await generate_outline(state)

    assert result["generation_status"] == "generating"
    assert len(RepairCapturingStoryLLMClient.prompts) >= 2
    repair_prompt = RepairCapturingStoryLLMClient.prompts[1]
    assert "A COMMISSIONED PREMISE HAS BEEN ASSIGNED TO THIS STORY" in repair_prompt


def test_outline_quality_directive_critical_public_proof_mismatch() -> None:
    directive = _sample_directive()
    outline = {
        "title": "Bronze Promises",
        "summary": "An apprentice repairs a mistake quietly.",
        "story_bible": {
            "protagonist": {"name": "Kani", "role": "apprentice"},
            "important_relationships": ["x"],
            "continuity_rules": ["y"],
            "named_entities": {"mentor": "z"},
            "name_rationale": "plausible names",
            "story_engine": {
                "social_world": "workshop",
                "conflict_engine": "deadline dispute",
                "resolution_mode": (
                    "a public demonstration before the court proves her skill"
                ),
                "authority_mode": "workshop hierarchy",
                "similarity_risk": "low",
            },
        },
        "pages": [
            {
                "plot_turn": "She fixes it.",
                "character_turn": "She grows.",
                "historical_fact_woven_in": "Bronze casting fact.",
                "scene_description": "a quiet furnace scene",
            }
        ],
    }

    issues = _outline_quality_issues(
        outline, page_count_min=1, page_count_max=3, premise_directive=directive
    )

    assert any(issue.startswith("CRITICAL:") for issue in issues)


def test_outline_quality_directive_title_shape_mismatch_is_repairable() -> None:
    directive = _sample_directive()
    outline = {
        "title": "The Bell of the River",
        "summary": "A story about a bell.",
        "story_bible": {
            "protagonist": {"name": "Kani", "role": "apprentice"},
            "important_relationships": ["x"],
            "continuity_rules": ["y"],
            "named_entities": {"mentor": "z"},
            "name_rationale": "plausible names",
        },
        "pages": [
            {
                "plot_turn": "turn",
                "character_turn": "turn",
                "historical_fact_woven_in": "fact",
            }
        ],
    }

    issues = _outline_quality_issues(
        outline, page_count_min=1, page_count_max=3, premise_directive=directive
    )

    assert any(
        "title_shape" in issue and not issue.startswith("CRITICAL:") for issue in issues
    )


def test_outline_quality_directive_compliant_outline_has_no_directive_issues() -> None:
    directive = _sample_directive()

    issues = _outline_quality_issues(
        _DIRECTIVE_COMPLIANT_OUTLINE,
        page_count_min=1,
        page_count_max=5,
        premise_directive=directive,
    )

    assert not any(issue.startswith("CRITICAL:") for issue in issues)
    assert not any("title_shape" in issue for issue in issues)
    assert not any("ending_register" in issue for issue in issues)


class SimilarityCatalogFirestore:
    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        pass

    async def list_catalog_entries(
        self, *, limit: int = 200, **_kwargs: Any
    ) -> list[dict[str, Any]]:
        return [
            {
                "id": "other-entry-1",
                "title": "The Bronze Keeper",
                "embedding": [1.0, 0.0],
            }
        ]


class CollidingThenSafeGeminiClient:
    embed_calls = 0

    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        pass

    async def generate(self, **_kwargs: Any) -> str:
        return json.dumps(
            {
                "overall_score": 0.95,
                "passed": True,
                "issues": [],
                "required_changes": [],
            }
        )

    async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
        CollidingThenSafeGeminiClient.embed_calls += 1
        if CollidingThenSafeGeminiClient.embed_calls == 1:
            return [[1.0, 0.0] for _ in texts]
        return [[0.0, 1.0] for _ in texts]


class AlwaysCollidingGeminiClient:
    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        pass

    async def generate(self, **_kwargs: Any) -> str:
        return json.dumps(
            {
                "overall_score": 0.95,
                "passed": True,
                "issues": [],
                "required_changes": [],
            }
        )

    async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
        return [[1.0, 0.0] for _ in texts]


class EmbedRaisesGeminiClient:
    def __init__(self, *_args: Any, **_kwargs: Any) -> None:
        pass

    async def generate(self, **_kwargs: Any) -> str:
        return json.dumps(
            {
                "overall_score": 0.95,
                "passed": True,
                "issues": [],
                "required_changes": [],
            }
        )

    async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
        raise RuntimeError("embedding service unavailable")


@pytest.mark.asyncio
async def test_generate_outline_directive_embedding_gate_regenerates_once_then_succeeds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    DirectiveStoryLLMClient.prompts = []
    DirectiveStoryLLMClient.tools_seen = []
    CollidingThenSafeGeminiClient.embed_calls = 0
    monkeypatch.setattr(nodes, "StoryLLMClient", DirectiveStoryLLMClient)
    monkeypatch.setattr(nodes, "GeminiClient", CollidingThenSafeGeminiClient)
    monkeypatch.setattr(nodes, "FirestoreService", SimilarityCatalogFirestore)

    directive = _sample_directive()
    state = _directive_outline_state(directive)

    result = await generate_outline(state)

    assert result["generation_status"] == "generating"
    assert len(DirectiveStoryLLMClient.prompts) == 2
    assert "too similar" in DirectiveStoryLLMClient.prompts[1]
    assert "The Bronze Keeper" in DirectiveStoryLLMClient.prompts[1]


@pytest.mark.asyncio
async def test_generate_outline_directive_embedding_gate_fails_after_second_collision(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    DirectiveStoryLLMClient.prompts = []
    DirectiveStoryLLMClient.tools_seen = []
    monkeypatch.setattr(nodes, "StoryLLMClient", DirectiveStoryLLMClient)
    monkeypatch.setattr(nodes, "GeminiClient", AlwaysCollidingGeminiClient)
    monkeypatch.setattr(nodes, "FirestoreService", SimilarityCatalogFirestore)

    directive = _sample_directive()
    state = _directive_outline_state(directive)

    result = await generate_outline(state)

    assert result["generation_status"] == "failed"
    assert result["failure_reason"] == "outline_similarity_collision"


@pytest.mark.asyncio
async def test_generate_outline_directive_embedding_gate_skips_on_embed_exception(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    DirectiveStoryLLMClient.prompts = []
    DirectiveStoryLLMClient.tools_seen = []
    monkeypatch.setattr(nodes, "StoryLLMClient", DirectiveStoryLLMClient)
    monkeypatch.setattr(nodes, "GeminiClient", EmbedRaisesGeminiClient)
    monkeypatch.setattr(nodes, "FirestoreService", SimilarityCatalogFirestore)

    directive = _sample_directive()
    state = _directive_outline_state(directive)

    result = await generate_outline(state)

    assert result["generation_status"] == "generating"
    assert result["title"] == "Bronze Promises by the Kaveri"
    # Only the initial outline call — the gate must not have triggered a regen.
    assert len(DirectiveStoryLLMClient.prompts) == 1


@pytest.mark.asyncio
async def test_generate_outline_similarity_gate_ignores_prior_attempt_at_same_directive(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    DirectiveStoryLLMClient.prompts = []
    DirectiveStoryLLMClient.tools_seen = []
    monkeypatch.setattr(nodes, "StoryLLMClient", DirectiveStoryLLMClient)
    monkeypatch.setattr(nodes, "GeminiClient", AlwaysCollidingGeminiClient)
    monkeypatch.setattr(nodes, "FirestoreService", EmptyCatalogFirestore)

    directive = _sample_directive()
    # A failed earlier attempt at this same commissioned premise left a memory
    # with an identical title and embedding; it must not count as a collision.
    state = _directive_outline_state(
        directive,
        existing_story_memories=[
            {
                "title": "Bronze Promises by the Kaveri",
                "embedding": [1.0, 0.0],
            }
        ],
    )

    result = await generate_outline(state)

    assert result["generation_status"] == "generating"
    assert len(DirectiveStoryLLMClient.prompts) == 1


@pytest.mark.asyncio
async def test_content_validator_page_over_hard_max_is_advisory_not_fatal() -> None:
    outline = [
        {"page_number": 1, "pacing": "standard", "scene_description": "A long day."}
    ]
    pages = [
        Page(
            number=1,
            content=_complete_page_with_words(1300),
            word_count=1300,
            image_description="A long day",
        )
    ]

    result = await content_validator(
        {
            "error": None,
            "pages": pages,
            "outline": json.dumps(outline),
            "target_page_count": 1,
            "page_count_min": 1,
            "page_count_max": 2,
            "page_min_words": 500,
            "page_target_min_words": 500,
            "page_target_max_words": 850,
            "page_max_words": 1500,
        }
    )

    assert result["content_valid"] is True
    assert result["error"] is None
    assert any("hard max" in issue for issue in result["quality_issues"])


@pytest.mark.asyncio
async def test_content_validator_under_min_page_sets_error_reason() -> None:
    outline = [
        {"page_number": 1, "pacing": "standard", "scene_description": "Too thin."}
    ]
    pages = [
        Page(
            number=1,
            content=_complete_page_with_words(200),
            word_count=200,
            image_description="Too thin",
        )
    ]

    result = await content_validator(
        {
            "error": None,
            "pages": pages,
            "outline": json.dumps(outline),
            "target_page_count": 1,
            "page_count_min": 1,
            "page_count_max": 2,
            "page_min_words": 500,
            "page_target_min_words": 500,
            "page_target_max_words": 850,
            "page_max_words": 1500,
        }
    )

    assert result["content_valid"] is False
    assert result["error"].startswith("Content validation failed:")
    assert "words (min" in result["error"]


@pytest.mark.asyncio
async def test_save_failed_with_directive_skips_memory_creation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class NoMemoryFirestore:
        memory_calls: list[str] = []
        catalog_calls: list[tuple[str, dict[str, Any]]] = []

        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def create_failed_story(self, _story: Story) -> None:
            return None

        async def create_story_memory(
            self, story_id: str, _memory: dict[str, Any]
        ) -> None:
            NoMemoryFirestore.memory_calls.append(story_id)

        async def update_catalog_entry(
            self, entry_id: str, fields: dict[str, Any]
        ) -> None:
            NoMemoryFirestore.catalog_calls.append((entry_id, fields))

    NoMemoryFirestore.memory_calls = []
    NoMemoryFirestore.catalog_calls = []
    monkeypatch.setattr(nodes, "FirestoreService", NoMemoryFirestore)

    state = {
        "story_id": "story-dir-fail",
        "empire_id": "chola-empire",
        "title": "Bronze Promises by the Kaveri",
        "subtitle": "",
        "summary": "",
        "genre_tags": [],
        "target_age": 14,
        "pages": [Page(number=1, content="Some page text.", image_description="x")],
        "qa_reports": [],
        "qa_score": 0.0,
        "revision_count": 0,
        "error": "content validation failed",
        "premise_directive": {"id": "catalog-entry-1", "directive_attempts": 0},
    }

    await save_failed(state)

    assert NoMemoryFirestore.memory_calls == []
    assert NoMemoryFirestore.catalog_calls == [
        ("catalog-entry-1", {"status": "planned", "directive_attempts": 1})
    ]


@pytest.mark.asyncio
async def test_save_story_publishes_catalog_entry_when_directive_present(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class SaveStoryCatalogFirestore:
        saved_story: Story | None = None
        catalog_calls: list[tuple[str, dict[str, Any]]] = []

        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def create_story(self, story: Story) -> None:
            SaveStoryCatalogFirestore.saved_story = story

        async def increment_published_story_count(self, _empire_id: str) -> None:
            return None

        async def create_story_memory(
            self, _story_id: str, _memory: dict[str, Any]
        ) -> None:
            return None

        async def update_catalog_entry(
            self, entry_id: str, fields: dict[str, Any]
        ) -> None:
            SaveStoryCatalogFirestore.catalog_calls.append((entry_id, fields))

    class MemoryGeminiClient:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def generate(self, **_kwargs: Any) -> str:
            return json.dumps({"protagonist_role": "Apprentice"})

        async def embed(self, texts: list[str], **_kwargs: Any) -> list[list[float]]:
            return [[0.1, 0.2] for _ in texts]

    SaveStoryCatalogFirestore.catalog_calls = []
    monkeypatch.setattr(nodes, "FirestoreService", SaveStoryCatalogFirestore)
    monkeypatch.setattr(nodes, "GeminiClient", MemoryGeminiClient)

    page = Page(
        number=1, content="Kani steadied the wax model by the river.", word_count=8
    )
    state: dict[str, Any] = {
        "empire_id": "chola-empire",
        "empire": None,
        "story_id": "story-directive-1",
        "title": "Bronze Promises",
        "subtitle": "",
        "summary": "",
        "genre_tags": [],
        "target_age": 14,
        "pages": [page],
        "qa_reports": [],
        "qa_score": 0.9,
        "revision_count": 0,
        "story_bible": {},
        "generation_status": "revision",
        "premise_directive": {"id": "catalog-entry-1", "directive_attempts": 0},
    }

    result = await save_story(state)

    assert result["generation_status"] == "published"
    assert SaveStoryCatalogFirestore.catalog_calls == [
        (
            "catalog-entry-1",
            {"status": "published", "consumed_by_story_id": "story-directive-1"},
        )
    ]


@pytest.mark.asyncio
async def test_save_failed_increments_directive_attempts_and_retires_at_three(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.pipeline.nodes as nodes

    class SaveFailedCatalogFirestore:
        catalog_calls: list[tuple[str, dict[str, Any]]] = []

        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        async def create_failed_story(self, _story: Story) -> None:
            return None

        async def update_catalog_entry(
            self, entry_id: str, fields: dict[str, Any]
        ) -> None:
            SaveFailedCatalogFirestore.catalog_calls.append((entry_id, fields))

    SaveFailedCatalogFirestore.catalog_calls = []
    monkeypatch.setattr(nodes, "FirestoreService", SaveFailedCatalogFirestore)

    base_state: dict[str, Any] = {
        "empire_id": "chola-empire",
        "title": "Bronze Promises",
        "subtitle": "",
        "summary": "",
        "genre_tags": [],
        "target_age": 14,
        "pages": [],
        "qa_reports": [],
        "qa_score": 0.0,
        "revision_count": 0,
        "error": "quality gate failed",
    }

    for expected_attempts, _expected_status in [
        (1, "planned"),
        (2, "planned"),
        (3, "failed"),
    ]:
        directive = {
            "id": "catalog-entry-1",
            "directive_attempts": expected_attempts - 1,
        }
        state = {
            **base_state,
            "story_id": f"story-fail-{expected_attempts}",
            "premise_directive": directive,
        }
        await save_failed(state)

    assert SaveFailedCatalogFirestore.catalog_calls == [
        ("catalog-entry-1", {"status": "planned", "directive_attempts": 1}),
        ("catalog-entry-1", {"status": "planned", "directive_attempts": 2}),
        ("catalog-entry-1", {"status": "failed", "directive_attempts": 3}),
    ]


@pytest.mark.asyncio
async def test_job_claim_directive_returns_claimed_entry() -> None:
    from app.jobs.generate_remaining_stories import _claim_directive

    class ClaimingFirestore:
        async def claim_catalog_entry(self, empire_id: str) -> dict[str, Any] | None:
            return {
                "id": "catalog-entry-1",
                "empire_id": empire_id,
                "status": "generating",
            }

    directive = await _claim_directive(ClaimingFirestore(), "chola-empire")  # type: ignore[arg-type]

    assert directive == {
        "id": "catalog-entry-1",
        "empire_id": "chola-empire",
        "status": "generating",
    }


@pytest.mark.asyncio
async def test_job_claim_directive_swallows_exception_and_returns_none() -> None:
    from app.jobs.generate_remaining_stories import _claim_directive

    class FailingFirestore:
        async def claim_catalog_entry(self, empire_id: str) -> dict[str, Any] | None:
            raise RuntimeError("firestore unavailable")

    directive = await _claim_directive(FailingFirestore(), "chola-empire")  # type: ignore[arg-type]

    assert directive is None
