"""Tests for reusable story-quality checks."""

from __future__ import annotations

from app.models.empire import Empire
from app.pipeline.story_quality import (
    anachronism_replacements,
    find_ai_prose_issues,
    find_awkward_generated_diction,
    find_banned_phrases,
    find_dialogue_tag_tics,
    find_echoed_image_motifs,
    find_explanation_density_issues,
    find_modern_voice_issues,
    find_repeated_phrases,
    find_repeated_story_engine,
    find_teen_clarity_issues,
    find_youth_authority_reward,
)


def test_repeated_story_engine_flags_public_proof_reuse() -> None:
    issues = find_repeated_story_engine(
        {
            "social_world": "market tax office",
            "conflict_engine": "false accusation over missing pearls",
            "resolution_mode": "public demonstration before judges in the court",
            "authority_mode": "local guild elders decide the verdict",
            "similarity_risk": "could become another courtroom proof story",
        },
        [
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


def test_youth_authority_reward_flags_broad_adult_power() -> None:
    issues = find_youth_authority_reward(
        "The fourteen-year-old apprentice was appointed chief inspector with "
        "authority over the port guild."
    )

    assert issues


def test_repeated_phrase_detection_is_advisory_and_specific() -> None:
    repeated = find_repeated_phrases(
        "the bronze bell answered clearly. "
        "the bronze bell answered clearly. "
        "the bronze bell answered clearly.",
        min_count=3,
    )

    assert repeated["bronze bell answered clearly"] == 3


def test_modern_voice_scan_flags_school_science_phrasing() -> None:
    issues = find_modern_voice_issues(
        "The organic fibers changed the fundamental pitch when he tried to flat the key. "
        "The fermentation ratio made the protein strings hydrophobic."
    )

    assert any("organic fibers" in issue for issue in issues)
    assert any("fundamental pitch" in issue for issue in issues)
    assert any("flat the key" in issue for issue in issues)
    assert any("fermentation ratio" in issue for issue in issues)
    assert any("protein strings" in issue for issue in issues)
    assert any("hydrophobic" in issue for issue in issues)


def test_ai_prose_scan_flags_cliches_abstract_closers_and_repetition() -> None:
    report = find_ai_prose_issues(
        "In the heart of the bustling port, his heart pounded. "
        "In the heart of the bustling port, his heart pounded. "
        "The bronze bell answered clearly. "
        "The bronze bell answered clearly. "
        "The bronze bell answered clearly. "
        "He was not just an apprentice but a keeper of truth.",
        repeated_phrase_min=3,
    )

    hard = "\n".join(report["hard"])
    assert "in the heart of" in hard
    assert "bustling" in hard
    assert "heart hammered/pounded" in hard
    assert "not just X but Y" in hard
    assert "bronze bell answered clearly" in hard


def test_ai_prose_scan_keeps_single_stock_body_reaction_advisory() -> None:
    report = find_ai_prose_issues(
        "His breath caught when the shell rang cleanly in the court.",
        repeated_phrase_min=3,
    )

    assert report["hard"] == []
    assert any("breath caught" in issue for issue in report["advisory"])


def test_ai_prose_scan_flags_echoed_image_motif() -> None:
    report = find_ai_prose_issues(
        "The oil went into the shell the way water goes into dry mud. "
        "By evening, the shell drank again like dry mud after rain.",
        repeated_phrase_min=3,
    )

    assert any("dry mud" in issue for issue in report["hard"])


def test_echoed_image_scan_does_not_flag_single_use() -> None:
    issues = find_echoed_image_motifs(
        "The oil went into the shell the way water goes into dry mud."
    )

    assert issues == []


def test_dialogue_tag_tic_scan_flags_repeated_voice_template() -> None:
    issues = find_dialogue_tag_tics(
        '"Come here," Valli said, her voice low. '
        '"No," Kannan replied. '
        '"The river is rising," Marudan shouted, his voice sharp.'
    )

    assert any("voice modifier" in issue for issue in issues)


def test_awkward_generated_diction_flags_malformed_number_phrase() -> None:
    issues = find_awkward_generated_diction(
        "It was fifteen three spits of a betel-nut ago, he said."
    )

    assert any("fifteen three" in issue for issue in issues)


def test_awkward_generated_diction_flags_distance_unit_as_rain() -> None:
    issues = find_awkward_generated_diction(
        "I carried the pot through three leagues of rain."
    )

    assert any("distance measure" in issue for issue in issues)


def test_awkward_generated_diction_flags_measure_time_weld() -> None:
    issues = find_awkward_generated_diction("It was fifteen viral three seasons ago.")

    assert any("measurement and a time phrase" in issue for issue in issues)


def test_awkward_generated_diction_flags_adult_lineage_validation() -> None:
    issues = find_awkward_generated_diction(
        "The boy has his grandfather's staff. Hold the line, child."
    )

    assert any("Adult-validation shortcut" in issue for issue in issues)


def test_awkward_generated_diction_flags_explained_stone_beat() -> None:
    issues = find_awkward_generated_diction(
        "The stone had seated itself perfectly into the bottom sill."
    )

    assert any("Explained beat" in issue for issue in issues)


def test_awkward_generated_diction_flags_repeated_material_failure_explanation() -> (
    None
):
    issues = find_awkward_generated_diction(
        "The water will make mud of it. "
        "The stone will turn to soup. "
        "The block will turn to porridge before dusk."
    )

    assert any("material-failure explanation" in issue for issue in issues)


def test_explanation_density_flags_classroom_like_craft_chains() -> None:
    text = (
        "The lime would harden because the ash held the oil. "
        "If the plaster met water too soon, the clay would soften. "
        "The resin seals the rope because the fiber drinks it. "
        "When the bronze cools, the wax shows the flaw. "
        "The stone fails because silt turns under pressure."
    )

    issues = find_explanation_density_issues(text, page_number=3)

    assert any("Explanation density" in issue for issue in issues)


def test_explanation_density_does_not_flag_normal_scene_detail() -> None:
    text = (
        "Valli pressed the wet rope into Maran's hands. "
        '"Hold it until I say," she said. '
        "Rain ran down the stone steps and filled the old chisel marks."
    )

    assert find_explanation_density_issues(text, page_number=2) == []


def test_teen_clarity_flags_abstract_or_school_like_phrasing() -> None:
    issues = find_teen_clarity_issues(
        "We do not have the luxury of a granite-mason's time. "
        "The mechanism depends on structural integrity."
    )

    joined = "\n".join(issues)
    assert "the luxury of" in joined
    assert "structural integrity" in joined


def test_banned_phrases_match_in_any_case() -> None:
    hits = find_banned_phrases(
        "The workshop was Bustling, and, Moreover, a rich tapestry of sound filled it."
    )

    assert {"bustling", "moreover", "tapestry"} <= set(hits)


def test_banned_phrases_empty_for_clean_text() -> None:
    text = "Arul steadied the wax model while Meena watched the fire."

    assert find_banned_phrases(text) == []


def test_anachronisms_depend_on_the_empire() -> None:
    def terms(name: str, period: str) -> set[str]:
        empire = Empire(
            id=name.lower(),
            name=name,
            name_native=name,
            time_period=period,
            region="India",
            capital=[],
            overview="",
        )
        return {pattern for pattern, _ in anachronism_replacements(empire)}

    assert r"\bgunpowder\b" in terms("Chola", "c. 850 CE - 1279 CE")
    assert r"\bgunpowder\b" not in terms("Mughal", "1526 CE - 1857 CE")
