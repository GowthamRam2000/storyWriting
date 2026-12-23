import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from app.models.page import Page
from app.models.story import Story

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "publish_agent_stories", ROOT / "scripts" / "publish_agent_stories.py"
)
assert SPEC and SPEC.loader
PUBLISHER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PUBLISHER)


def test_preserve_existing_media_matches_pages_by_number() -> None:
    created_at = datetime(2025, 1, 2, tzinfo=UTC)
    published_at = datetime(2025, 1, 3, tzinfo=UTC)
    existing = Story(
        id="story-1",
        empire_id="pallava-empire",
        title="Old title",
        pages=[
            Page(
                number=2,
                content="Old second page",
                image_url="gs://bucket/page-2.png",
                image_prompt="second page prompt",
                image_alt_text="Second page",
            ),
            Page(
                number=1,
                content="Old first page",
                image_url="gs://bucket/page-1.png",
                image_description="first page scene",
            ),
        ],
        cover_image_url="gs://bucket/cover.png",
        created_at=created_at,
        published_at=published_at,
    )
    repaired = Story(
        id="story-1",
        empire_id="pallava-empire",
        title="Repaired title",
        pages=[
            Page(number=1, content="Repaired first page"),
            Page(number=2, content="Repaired second page"),
        ],
    )

    count = PUBLISHER.preserve_existing_media(repaired, existing)

    assert count == 2
    assert repaired.pages[0].image_url == "gs://bucket/page-1.png"
    assert repaired.pages[0].image_description == "first page scene"
    assert repaired.pages[1].image_url == "gs://bucket/page-2.png"
    assert repaired.pages[1].image_prompt == "second page prompt"
    assert repaired.cover_image_url == "gs://bucket/cover.png"
    assert repaired.created_at == created_at
    assert repaired.published_at == published_at


def _story(*pages: Page) -> Story:
    return Story(id="s", empire_id="chola-empire", title="T", pages=list(pages))


def test_art_pages_move_paintings_in_order() -> None:
    existing = _story(
        Page(number=4, content="d", image_url="gs://bucket/second.png"),
        Page(number=1, content="a", image_url="gs://bucket/first.png"),
        Page(number=2, content="b"),
    )
    retold = _story(*(Page(number=n, content="new") for n in (1, 2, 3)))

    assert PUBLISHER.preserve_existing_media(retold, existing, [2, 3]) == 2
    assert [page.image_url for page in retold.pages] == [
        None,
        "gs://bucket/first.png",
        "gs://bucket/second.png",
    ]
    with pytest.raises(SystemExit):
        PUBLISHER.preserve_existing_media(retold, existing, [2])


def test_load_story_counts_reading_time(tmp_path: Path) -> None:
    path = tmp_path / "01_story.json"
    path.write_text(
        json.dumps(
            {
                "id": "s",
                "empire_id": "chola-empire",
                "title": "T",
                "qa_score": 0.9,
                "pages": [{"number": 1, "content": "word " * 1980}],
            }
        )
    )

    assert PUBLISHER.load_story(path).estimated_read_time_min == 9
