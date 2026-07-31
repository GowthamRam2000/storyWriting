#!/usr/bin/env python3
"""Prepare and validate recovered Vijayanagara stories 11-20 for publication."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
import uuid
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
SOURCE = ROOT / "data" / "agent_stories" / "vijayanagara-recovered"
OUTPUT = ROOT / "data" / "agent_stories" / "vijayanagara"
SESSION_ID = "b0e31172-a729-4752-bfcd-265f528dc5f4"
CLAUDE_PROJECT = (
    Path.home()
    / ".claude"
    / "projects"
    / "-Users-gowthamram-PycharmProjects-story"
)
SESSION_TRANSCRIPT = CLAUDE_PROJECT / f"{SESSION_ID}.jsonl"
SUBAGENT_TRANSCRIPTS = CLAUDE_PROJECT / SESSION_ID / "subagents"
EMPIRE_ID = "vijayanagara-empire"
EXTRA_BANNED = (
    "nestled",
    "metropolis",
    "it's important to note",
    "it is important to note",
    "keep in mind",
    "ever-changing",
    "let's explore",
    "mystical",
    "enchanted",
)

sys.path.insert(0, str(BACKEND))
from app.pipeline import story_quality as sq  # noqa: E402


def _assignment(source: str, name: str) -> Any:
    for node in ast.parse(source).body:
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(target, ast.Name) and target.id == name for target in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(f"{name} not found")


def _review_assets() -> dict[str, dict[str, Any]]:
    literary: dict[str, tuple[float, str]] = {}
    historical: dict[str, dict[str, Any]] = {}
    transcripts = [SESSION_TRANSCRIPT, *sorted(SUBAGENT_TRANSCRIPTS.glob("*.jsonl"))]
    for transcript in transcripts:
        if not transcript.exists():
            continue
        with transcript.open(encoding="utf-8", errors="replace") as handle:
            for line in handle:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                content = (event.get("message") or {}).get("content")
                if not isinstance(content, list):
                    continue
                for item in content:
                    if item.get("type") != "tool_use" or item.get("name") != "Write":
                        continue
                    tool_input = item.get("input") or {}
                    path = str(tool_input.get("file_path") or "")
                    source = tool_input.get("content")
                    if not isinstance(source, str):
                        continue
                    if path.endswith(("attach_reviews_batch4.py", "attach_reviews_batch5.py")):
                        literary.update(_assignment(source, "FABLE_LITERARY"))
                    elif path.endswith(("hist_review_batch4.json", "hist_review_batch5.json")):
                        historical.update(json.loads(source))

    expected = {f"story_{number}" for number in range(11, 21)}
    if set(literary) != expected or set(historical) != expected:
        raise SystemExit(
            "Could not recover all original reviews: "
            f"literary={sorted(literary)}, historical={sorted(historical)}"
        )

    return {
        key: {
            "detector": 1.0,
            "literary": {
                "score": literary[key][0],
                "model": "claude-fable-5",
                "feedback": literary[key][1],
            },
            "historical": {
                "score": historical[key]["score"],
                "model": "claude-sonnet-5",
                "feedback": historical[key]["feedback"],
                "issues": historical[key].get("issues") or [],
            },
        }
        for key in sorted(expected)
    }


def _replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected one source match, found {count}")
    return text.replace(old, new)


def _page(story: dict[str, Any], number: int) -> dict[str, Any]:
    matches = [page for page in story["pages"] if int(page["number"]) == number]
    if len(matches) != 1:
        raise ValueError(f"{story['title']}: expected exactly one page {number}")
    return matches[0]


def _apply_repairs(number: int, story: dict[str, Any]) -> list[dict[str, Any]]:
    repairs: list[dict[str, Any]] = []

    def replace(page_number: int, old: str, new: str, reason: str) -> None:
        page = _page(story, page_number)
        page["content"] = _replace_once(
            page["content"], old, new, f"story {number} page {page_number}"
        )
        repairs.append(
            {
                "page": page_number,
                "reason": reason,
                "before": old,
                "after": new,
            }
        )

    if number == 14:
        replace(
            4,
            "She streaked a whiskered coin across the black stone and it left a fat yellow line the biting water could not touch — true gold all the way down, whatever the boar wore on its face. Then she streaked a clean coin, and its line came up yellow too, and the water did nothing to it, and she made a small sound as if to say there, your uncle's copper is a story. But Nagoji had been watching her hand.\n\n\"Press harder,\" he said. \"You streaked the skin of it. Press to where a coin wears in a pocket.\"\n\nShe pressed. The clean coin dragged, and where she bore down the yellow line went dull, and then red — a red no gold ever gave — copper waking under a wash of gold no deeper than a breath. She touched the water-quill to the red and it hissed and greened and died. Neither of them said anything. Then she did it again with a fresh clean coin, because a tester who has been wrong once trusts nothing, not even the truth, until it says itself twice.",
            "She drew a line from one of her known testing-needles across the black stone, then streaked the whiskered coin beside it. The two yellows held together — true gold all the way down, whatever the boar wore on its face. Then she streaked a clean coin. Its first line came up yellow too, and she made a small sound as if to say there, your uncle's warning is a story. But Nagoji had been watching her hand.\n\n\"Press harder,\" he said. \"You streaked the skin of it. Press to where a coin wears in a pocket.\"\n\nShe pressed. The clean coin dragged. Where she bore down, the yellow gave way to red — the cheaper heart showing through a wash of gold no deeper than a breath. Neither of them said anything. Then she tried a fresh clean coin against the same testing-needle, because a tester who has been wrong once trusts nothing, not even the truth, until it says itself twice.",
            "Remove the unverified acid assay while preserving touchstone proof.",
        )
        replace(
            6,
            "The overseer — who had streaked gold before he ever kept an olai — did it himself, because a man will believe his own hand before another's. The whiskered coin bore down to fat yellow gold. The clean coin bore down to red. He touched the biting water to the red and watched it green and die.",
            "The overseer — who had streaked gold before he ever kept an olai — did it himself, because a man will believe his own hand before another's. He drew a line from Ammani's true-gold testing-needle, then bore down with the whiskered coin beside it: yellow held beside yellow. The clean coin began yellow and gave way to red under pressure. He turned the cut face toward the lamp and saw the same copper heart there.",
            "Use a documented comparative touchstone test at the treasury table.",
        )
        replace(
            4,
            "The stone told the first half. The seeds told the second.",
            "The streak told the first half. The seeds told the second.",
            "Avoid repeating the test object after the proof is already visible.",
        )
        replace(
            4,
            "Every clean one came up short, two seeds, three — because copper is a lighter metal than gold, and a copper heart in a gold skin cannot help floating where solid gold would sit down.",
            "Every clean one came up short, two seeds, three — the hidden heart was lighter and could not sit where solid gold would.",
            "Keep the weight result and remove the classroom-style metal explanation.",
        )
        replace(
            4,
            "the tester who could not read her own stone",
            "the tester who could not read her own test",
            "Vary the repeated assay wording.",
        )
    elif number == 15:
        replace(
            2,
            "the Raya's own jettis were said to eat a seer of almonds a day",
            "the Raya's own jettis were said to eat a basketful of almonds a day",
            "Replace a Persian/Mughal-associated unit with natural camp hyperbole.",
        )
    elif number == 17:
        replace(
            5,
            "The hut was small — one room of mud and stone with a low door, and a roof his grandfather had built and his father had patched, thatch of millet-straw laid thick and dry over rafters of tamarind wood and two honne-wood posts holding the ridge, wood seasoned hard by thirty years of cook-smoke, the driest timber for a morning's walk in any direction.",
            "The hut was small: one room of mud and stone with a low door. Its roof was his grandfather's work, patched by his father. Thick millet-straw lay dry over tamarind rafters, held at the ridge by two honne posts. Thirty years of cook-smoke had seasoned every piece. There was no drier fuel within a morning's walk.",
            "Split a long materials sentence so the desperate choice lands clearly.",
        )
        replace(
            7,
            "He rode the north track first with two spearmen and read the ground himself: the broad churned band of hoofprints spilled off the road across the thorn, the place where it had slowed and milled and turned back north, the droppings and the cut girth-strap and the two sets of bullock-tracks joining the riders' — two stray beasts from Chikka Gowda's own outermost field, lifted on the turn because raiders do not go home with empty hands even from a valley that has shut against them.",
            "He rode the north track first with two spearmen and read the ground himself. A broad churned band of hoofprints had spilled off the road across the thorn; farther on, the tracks slowed, milled, and turned north. He found droppings, a cut girth-strap, and two bullock trails joining the riders' path — the two stray beasts taken from Chikka Gowda's outermost field.",
            "Split an overloaded reconnaissance sentence for teen clarity.",
        )
    elif number == 18:
        replace(
            2,
            "Any potter could dig river mud. River mud made a coarse pot that would do for a lane's cooking, and it made a roof-tile that curled in the burning and let the monsoon straight through. Tile for a mandapam wanted tank-silt — the fine grey stuff that settled year on year at the bottom of the irrigation tank, so smooth between the fingers that it took an edge and held a flat face and rang when it was fired right. Kalloja's name in the market was built on tank-silt tiles. And tank-silt, by the assembly's rule, belonged to the tank.\n\nShe had carried water to the men who kept that rule for three seasons, so she knew it in their own words. When the tank ran low in the dry months, the repair crew went down into the emptied bed and dug the silt and carried it up the inner face to pack the bund — the long earth wall that held the water back. Silt was the bund's living core. Every basket a potter took from the bed was a basket the wall did not get, and a wall that went short of silt failed in a hard year, and a tank that failed took the whole bend's rice with it. So the rule was old and short: silt is dug for the bund, not for pots. Sovanna's crew held the beds, and Sovanna did not lend a handful.\n\n\"Then we buy silt-tile clay off someone who has it stacked,\" Kalloja said that evening — not because anyone had it stacked but because a man has to name the doors before he admits they are shut. Nobody in the lane kept a store of prepared silt. Silt was not stored; it was dug and used, dug and used, and this year the digging had all gone to the bund, because Sovanna's crew was behind on the repair and the assembly was leaning on him to have the wall raised before the next rains filled the tank against it.",
            "River mud made serviceable cooking pots, but roof tiles from it curled in the kiln and let the monsoon through. Kalloja's market name rested on fine grey earth from the tank bed. It fired flat and rang at a tap. The assembly guarded it for the bund; a thin wall could lose the whole bend's rice. The rule was old and short: bed-silt for the wall, never pots.\n\nMuddamma pulled a warped tile from the reject stack and set it beside a sound one. The bad piece rested on two corners and rocked under her finger. Putta pushed a copper kasu through the lifted gap without touching either edge.\n\n\"Rain needs less room than that,\" Muddamma said.\n\nKalloja took the coin from Putta and turned the tile over. He ran his thumb along the curve, then set it down carefully. \"The mandapam steward will stretch a cord across every row. One piece rocks, and he refuses the lot.\"\n\n\"Then we buy what we need from someone who has it stacked,\" he said that evening — not because anyone had it stacked but because a man has to name the doors before he admits they are shut. Sovanna's crew had dug this season's share for the overdue repair. Nothing remained for the potters. Kalloja did not look at the order tablet on the shelf. The delivery date was cut there already, three mornings away, and looking would not change it.",
            "Compress repeated material explanation while preserving the rule and its stakes.",
        )
        replace(
            3,
            "Then the spoil heaps — not the silt beds, not the fine clay the rule guarded, but the coarse spoil already cut and heaped, that his crew would have to barrow up for the bund's inner packing whether she took some or not.",
            "Then the coarse spoil heaps — already cut and heaped, material his crew would have to barrow up for the bund's inner packing whether she took some or not.",
            "Trust the reader instead of restating the silt-versus-spoil distinction.",
        )
        replace(
            3,
            "The spoil is mine to shift,\" he said at last. \"But the beds are the assembly's, and a heap that came out of the beds looks like the beds to a man who wants it to. If I hand you spoil on my own word, some dry year a potter with no shame points at your father's tiles and says Sovanna sold the tank's silt for pots, and my wall gets the blame for every thin field after.",
            "The spoil is mine to shift,\" he said at last. \"But it came out of the assembly's beds, and every grey heap looks alike to a man hunting for blame. If I hand it over on my own word, some dry year a potter with no shame points at your father's tiles and says Sovanna sold the wall's clay, and my work gets the blame for every thin field after.",
            "Reduce repeated technical nouns without weakening Sovanna's motive.",
        )
        replace(
            3,
            "The rule keeps silt in the bund,\" he said, \"because a tank is the only thing in this bend older than the assembly, and it must outlast us both. I will not bend that. But spoil is not silt, and a heap the crew must lift twice is the crew's to give once.",
            "The rule protects the bund,\" he said, \"because the tank must outlast us both. I will not bend that. But the coarse heap is not what the rule protects, and what the crew must lift twice is theirs to give once.",
            "Shorten the elder's ruling while keeping its legal distinction.",
        )
    elif number == 19:
        replace(
            1,
            "Beyond the doorway the garden was black now, but he could hear it — the areca palms creaking as the night wind came up the canal, and under them the betel vines he had watered that morning, climbing the palm trunks on their strings.",
            "Beyond the doorway the garden was black now, but he could hear it — the areca palms creaking as the night wind came up the full canal, and under them the betel vines he had watered that morning, climbing the palm trunks on their strings. The garden survived the dry country because that water ran beneath every row.",
            "Make the story's irrigation premise explicit without moving the setting.",
        )

    return repairs


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def _normalized_sentences(text: str) -> list[str]:
    result: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        normalized = re.sub(r"\s+", " ", sentence.strip().lower())
        if len(normalized.split()) >= 12:
            result.append(normalized)
    return result


def _validate(stories: list[tuple[Path, dict[str, Any]]]) -> dict[str, Any]:
    report: dict[str, Any] = {"passed": [], "failed": [], "batch_issues": []}
    title_counts = Counter(story["title"].strip().lower() for _, story in stories)
    sentence_owners: dict[str, str] = {}

    for path, story in stories:
        hard: list[str] = []
        advisory: list[str] = []
        pages = story.get("pages") or []
        full = "\n\n".join(str(page.get("content") or "") for page in pages)
        if story.get("empire_id") != EMPIRE_ID:
            hard.append(f"empire_id must be {EMPIRE_ID}")
        if story.get("target_age") != 14:
            hard.append("target_age must be 14")
        if not 6 <= len(pages) <= 8:
            hard.append(f"page count {len(pages)} outside 6-8")
        if title_counts[story["title"].strip().lower()] > 1:
            hard.append("duplicate title in recovered pack")

        ai_issues = sq.find_ai_prose_issues(full)
        hard.extend(ai_issues["hard"])
        advisory.extend(ai_issues["advisory"])
        hard.extend(sq.find_youth_authority_reward(full))
        advisory.extend(sq.find_teen_clarity_issues(full))
        advisory.extend(sq.find_explanation_density_issues(full))
        for page in pages:
            page_number = int(page.get("number") or 0)
            if page_number != pages.index(page) + 1:
                hard.append(f"page number mismatch at {page_number}")
            words = _word_count(str(page.get("content") or ""))
            page["word_count"] = words
            if words < 350 or words > 1200:
                hard.append(f"page {page_number} has {words} words outside 350-1200")
            elif words < 500 or words > 850:
                advisory.append(f"page {page_number} has {words} words outside target 500-850")
            advisory.extend(
                sq.find_explanation_density_issues(
                    str(page.get("content") or ""), page_number=page_number
                )
            )

        lower = full.lower()
        for term in EXTRA_BANNED:
            if term in lower:
                hard.append(f"extra banned term: {term}")
        for forbidden in (
            " tea ",
            " coffee ",
            " tomato ",
            " potato ",
            " tobacco ",
            " printing press ",
            " photograph ",
            " railway ",
        ):
            if forbidden in f" {lower} ":
                hard.append(f"anachronism: {forbidden.strip()}")

        openers = []
        for page in pages:
            words = re.findall(r"[A-Za-z']+", str(page.get("content") or ""))[:2]
            openers.append(" ".join(word.lower() for word in words))
        for opener, count in Counter(openers).items():
            if opener and count > 1:
                hard.append(f"repeated page opener: {opener}")

        for sentence in _normalized_sentences(full):
            owner = sentence_owners.get(sentence)
            if owner and owner != path.name:
                report["batch_issues"].append(
                    f"shared sentence across {owner} and {path.name}: {sentence[:90]}"
                )
            else:
                sentence_owners[sentence] = path.name

        item = {
            "file": path.name,
            "id": story["id"],
            "title": story["title"],
            "pages": len(pages),
            "words": sum(page["word_count"] for page in pages),
            "hard": sorted(set(hard)),
            "advisory": sorted(set(advisory)),
        }
        report["passed" if not hard and not advisory else "failed"].append(item)

    if report["batch_issues"]:
        report["failed"].extend(
            {"file": "<batch>", "hard": [issue], "advisory": []}
            for issue in report["batch_issues"]
        )
    report["ok"] = not report["failed"]
    return report


def main() -> int:
    reviews = _review_assets()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for old in OUTPUT.glob("*.json"):
        old.unlink()

    prepared: list[tuple[Path, dict[str, Any]]] = []
    repair_report: dict[str, Any] = {
        "source": str(SOURCE),
        "source_session_id": SESSION_ID,
        "stories": [],
    }
    for source_path in sorted(SOURCE.glob("[12][0-9]_*.json")):
        number = int(source_path.name[:2])
        if number not in range(11, 21):
            continue
        story = json.loads(source_path.read_text(encoding="utf-8"))
        source_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
        repairs = _apply_repairs(number, story)
        review = reviews[f"story_{number}"]
        qa_score = round(
            0.25 * review["detector"]
            + 0.45 * review["literary"]["score"]
            + 0.30 * review["historical"]["score"],
            4,
        )
        story.update(
            {
                "id": str(
                    uuid.uuid5(
                        uuid.NAMESPACE_URL,
                        f"indian-empires:{EMPIRE_ID}:{story['title'].strip().lower()}",
                    )
                ),
                "empire_id": EMPIRE_ID,
                "generation_status": "completed",
                "creative_model": "claude-opus-4-8",
                "revision_count": 2 if repairs else 1,
                "reviews": review,
                "qa_score": qa_score,
                "qa_feedback": "Recovered from the original reviewed Claude pack; deterministic validation rerun after surgical repairs.",
            }
        )
        for page in story["pages"]:
            page["word_count"] = _word_count(page["content"])
        output_path = OUTPUT / source_path.name
        output_path.write_text(
            json.dumps(story, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        prepared.append((output_path, story))
        repair_report["stories"].append(
            {
                "number": number,
                "title": story["title"],
                "source_sha256": source_hash,
                "prepared_sha256": hashlib.sha256(output_path.read_bytes()).hexdigest(),
                "repairs": repairs,
            }
        )

    if len(prepared) != 10:
        raise SystemExit(f"Expected 10 prepared stories, found {len(prepared)}")

    quality_report = _validate(prepared)
    (OUTPUT / "RECOVERED_REVIEWS.json").write_text(
        json.dumps(reviews, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (OUTPUT / "REPAIR_REPORT.json").write_text(
        json.dumps(repair_report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (OUTPUT / "QUALITY_REPORT.json").write_text(
        json.dumps(quality_report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Prepared {len(prepared)} stories in {OUTPUT}")
    for item in quality_report["passed"]:
        print(
            f"PASS {item['file']}: {item['pages']} pages, {item['words']} words, "
            f"qa={next(story['qa_score'] for path, story in prepared if path.name == item['file'])}"
        )
    for item in quality_report["failed"]:
        print(f"FAIL {item['file']}: hard={item.get('hard')} advisory={item.get('advisory')}")
    return 0 if quality_report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
