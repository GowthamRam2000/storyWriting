import importlib.util
from pathlib import Path
from typing import Any

from app.models.page import Page
from app.models.story import Story

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "generate_reader_qa_starters", ROOT / "scripts" / "generate_reader_qa_starters.py"
)
assert SPEC and SPEC.loader
STARTERS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STARTERS)


class StubGeminiClient:
    """Returns canned payloads in order and records the prompts it received."""

    def __init__(self, responses: list[str]) -> None:
        self.responses = list(responses)
        self.prompts: list[str] = []

    async def generate(self, **kwargs: Any) -> str:
        self.prompts.append(str(kwargs.get("user_prompt", "")))
        if not self.responses:
            raise AssertionError("stub gemini called more times than expected")
        return self.responses.pop(0)


def _story(**overrides: Any) -> Story:
    payload: dict[str, Any] = {
        "id": "story-1",
        "empire_id": "chola-empire",
        "title": "The Bronze Messenger",
        "summary": "A young apprentice carries a secret through Thanjavur.",
        "pages": [
            Page(number=1, content="Kannan waited near the bronze workshop."),
            Page(number=2, content="The guild master finally opened the mould."),
        ],
        "generation_status": "published",
    }
    payload.update(overrides)
    return Story(**payload)


GOOD_PAYLOAD = (
    '{"questions": ["Who was Kannan apprenticed to?", '
    '"How did Chola smiths cast bronze?", '
    '"Why did the guild master hide it?", '
    '"What was Thanjavur famous for?"]}'
)


def test_parse_starters_accepts_clean_list() -> None:
    starters = STARTERS._parse_starters(GOOD_PAYLOAD)

    assert starters == [
        "Who was Kannan apprenticed to?",
        "How did Chola smiths cast bronze?",
        "Why did the guild master hide it?",
        "What was Thanjavur famous for?",
    ]


def test_parse_starters_tolerates_code_fence() -> None:
    fenced = f"```json\n{GOOD_PAYLOAD}\n```"

    assert len(STARTERS._parse_starters(fenced)) == STARTERS.STARTER_COUNT


def test_parse_starters_rejects_junk_and_bad_shapes() -> None:
    assert STARTERS._parse_starters("not json at all") == []
    assert STARTERS._parse_starters('{"questions": "nope"}') == []
    # Only three questions.
    assert (
        STARTERS._parse_starters(
            '{"questions": ["Who is Kannan?", "Where is Thanjavur?", "Why bronze?"]}'
        )
        == []
    )
    # Missing question mark.
    assert (
        STARTERS._parse_starters(
            '{"questions": ["Who is Kannan?", "Where is Thanjavur?", '
            '"Why bronze?", "Tell me about the mould."]}'
        )
        == []
    )
    # Over the 12-word budget.
    long_question = " ".join(["word"] * 13) + "?"
    assert (
        STARTERS._parse_starters(
            '{"questions": ["Who is Kannan?", "Where is Thanjavur?", '
            f'"Why bronze?", "{long_question}"]}}'
        )
        == []
    )


async def test_generate_starters_returns_clean_list() -> None:
    gemini = StubGeminiClient([GOOD_PAYLOAD])

    starters = await generate(gemini)

    assert len(starters) == STARTERS.STARTER_COUNT
    assert len(gemini.prompts) == 1
    assert "The Bronze Messenger" in gemini.prompts[0]


async def test_generate_starters_retries_once_then_skips() -> None:
    gemini = StubGeminiClient(["junk", '{"questions": []}'])

    starters = await generate(gemini)

    assert starters == []
    assert len(gemini.prompts) == 2
    assert STARTERS.STARTER_RETRY_SUFFIX.strip() in gemini.prompts[1]


async def test_generate_starters_recovers_on_retry() -> None:
    gemini = StubGeminiClient(["junk", GOOD_PAYLOAD])

    starters = await generate(gemini)

    assert len(starters) == STARTERS.STARTER_COUNT
    assert len(gemini.prompts) == 2


async def test_generate_starters_skips_on_client_error() -> None:
    class ExplodingClient(StubGeminiClient):
        async def generate(self, **kwargs: Any) -> str:
            raise RuntimeError("network down")

    assert await generate(ExplodingClient([])) == []


async def generate(gemini: Any) -> list[str]:
    return await STARTERS.generate_starters(gemini, _story(), model="gemini-3.5-flash")


def test_story_with_existing_starters_is_skipped() -> None:
    story = _story(reader_qa_starters=["Who is Kannan?"])

    assert STARTERS.should_skip(story, force=False) is True
    assert STARTERS.should_skip(story, force=True) is False
    assert STARTERS.should_skip(_story(), force=False) is False


def test_story_model_round_trips_reader_qa_starters() -> None:
    starters = ["Who is Kannan?", "Why bronze?"]
    story = _story(reader_qa_starters=starters)

    payload = story.to_firestore()
    assert payload["reader_qa_starters"] == starters

    restored = Story.from_firestore(story.id, payload)
    assert restored.reader_qa_starters == starters

    # API serialization is camelCase (FastAPI dumps response models by alias).
    assert story.model_dump(by_alias=True)["readerQaStarters"] == starters
    # Firestore docs written before this field must still load.
    legacy = {
        key: value for key, value in payload.items() if key != "reader_qa_starters"
    }
    assert Story.from_firestore("story-2", legacy).reader_qa_starters == []
    # camelCase docs (if any writer used aliases) load too.
    assert (
        Story.from_firestore(
            "story-3", {**legacy, "readerQaStarters": starters}
        ).reader_qa_starters
        == starters
    )
