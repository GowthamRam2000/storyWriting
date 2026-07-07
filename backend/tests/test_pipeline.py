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
    _build_story_tool_report,
    _character_descriptions_for_image,
    _clean_page_content,
    _combine_truncated_page,
    _format_story_tool_report,
    _generate_one_image_prompt,
    _image_qa_passes,
    _image_repair_prompt,
    _image_required_anchors,
    _image_visual_qa_passes,
    _outline_quality_issues,
    _page_count_distribution,
    _page_quality_issues,
    _parse_json,
    _sanitize_image_prompt_for_imagen,
    _select_image_pages,
    _structured_json_think_allowed,
    _story_bible_sweep,
    _visual_qa_anchors_for_image_prompt,
    adversarial_editor_qa,
    content_quality_router,
    content_validator,
    image_qa_router,
    revision_router,
    write_pages,
)
from app.pipeline.prompts import STORY_OUTLINE_PROMPT, STORY_WRITER_SYSTEM
from app.services.ollama_client import OllamaClient, effective_temperature, is_kimi_k2_model


def test_parse_json_salvages_trailing_garbage() -> None:
    # Real failure shape from the adversarial editor at temperature 1.0:
    # valid JSON followed by stray fragments before the closing brace.
    raw = (
        '{\n'
        '  "overall_score": 0.78,\n'
        '  "passed": false,\n'
        '  "issues_found": ["Page 1: repeated dialogue-tag formula"],\n'
        '  "worst_habit": "Repetitive tag formulas."\n'
        'to prose construction."\n'
        '."\n'
        '}'
    )
    parsed = _parse_json(raw)
    assert not parsed.get("_parse_fallback")
    assert parsed["overall_score"] == 0.78
    assert parsed["worst_habit"] == "Repetitive tag formulas."


def test_graph_failure_router_stops_failed_states() -> None:
    router = _failed_or("write_pages")

    assert router({"generation_status": "failed", "error": "parse failed"}) == "save_failed"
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
        self, empire_id: str, limit: int = 50, offset: int = 0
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
        content = "\n\n".join(paragraph for _ in range(7))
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
        if "CONTINUE THE TRUNCATED PAGE" in user_prompt or "ran out of space" in user_prompt:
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
        content = "\n\n".join(paragraph for _ in range(7))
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
        if "HISTORICAL ACCURACY" in system:
            payload = {
                "overall_score": 0.93,
                "passed": True,
                "categories": {},
                "revision_suggestions": [],
            }
        elif "VOICE QUALITY" in system:
            payload = {
                "overall_score": 0.94,
                "passed": True,
                "checklist": {},
                "banned_words_found": [],
                "revision_suggestions": [],
            }
        elif "NARRATIVE STRUCTURE" in system:
            payload = {
                "overall_score": 0.91,
                "passed": True,
                "category_scores": {},
                "revision_suggestions": [],
            }
        elif "CONTINUITY" in system or "story bible" in system.lower():
            payload = {
                "overall_score": 0.92,
                "passed": True,
                "category_scores": {},
                "revision_suggestions": [],
            }
        elif "LITERARY QUALITY" in system or "CHILD APPEAL" in system:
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


def test_revision_router_keeps_story_doctor_first() -> None:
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

    assert route == "story_doctor"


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

    issues = _outline_quality_issues(outline, empire=empire, page_count_min=1, page_count_max=3)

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
    pages = [Page(number=1, content="Maran tuned the yazh beside Sembiyan.", word_count=7)]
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
