import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VARIETY = _script("check_pack_variety")
GATE = _script("gate_agent_stories")
PUBLISHER = _script("publish_agent_stories")


def _plan(count: int, **shared: str) -> list[dict]:
    return [
        {
            "file": f"{i:02d}_story.json",
            "teller": "third-past",
            "voice": f"voice {i}",
            "ending_move": list(VARIETY.ENDINGS)[i],
            "turn": f"turn {i}",
            **shared,
        }
        for i in range(1, count + 1)
    ]


def test_plan_flags_overused_endings_and_missing_fields() -> None:
    stories = _plan(5, teller="third-present")
    assert any("third-present" in p for p in VARIETY.plan_problems(stories))
    assert any(
        "keeps-silent" in p
        for p in VARIETY.plan_problems(_plan(5, ending_move="keeps-silent"))
    )
    assert any(
        "unknown ending_move" in p
        for p in VARIETY.plan_problems(_plan(1, ending_move="a wax nose"))
    )
    assert VARIETY.plan_problems([{"file": "01_a.json"}])[0].endswith(
        "teller, voice, ending_move, turn"
    )


def test_plan_passes_a_varied_pack() -> None:
    stories = _plan(5)
    stories[0]["teller"], stories[1]["teller"] = "first-adult", "plural"
    assert VARIETY.plan_problems(stories) == []


def test_plan_flags_a_pack_whose_endings_circle_back() -> None:
    stories = _plan(5)
    stories[0]["teller"], stories[1]["teller"] = "first-adult", "plural"
    for story in stories[:2]:
        story["returns_to_start"] = True
    assert VARIETY.plan_problems(stories) == []
    stories[2]["returns_to_start"] = True
    assert any("return to page one" in p for p in VARIETY.plan_problems(stories))


def test_index_names_are_read_from_block_lists(tmp_path: Path) -> None:
    (tmp_path / "INDEX.yaml").write_text(
        "stories:\n"
        "- file: 01_a.json\n  protagonist: Asha\n  supporting_names:\n  - Ravi\n"
        "- file: 02_b.json\n  protagonist: Ravi\n  supporting_names: []\n"
    )
    assert any("Ravi" in issue for issue in GATE.batch_index_name_issues(tmp_path))


def test_publish_notices_text_changed_after_review() -> None:
    pages = [{"content": "One  two."}, {"content": "Three."}]
    sha = PUBLISHER.story_text_sha(pages)
    raw = {"pages": pages, "reviews": {"literary": {"text_sha": sha}, "historical": {}}}
    assert PUBLISHER.unreviewed_kinds(raw) == []
    raw["pages"] = [{"content": "One two. Three."}]
    assert PUBLISHER.unreviewed_kinds(raw) == []
    raw["pages"] = [{"content": "One two. Four."}]
    assert PUBLISHER.unreviewed_kinds(raw) == ["literary"]
