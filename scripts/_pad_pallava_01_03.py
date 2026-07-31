#!/usr/bin/env python3
"""Append unique expansion paragraphs to under-length pages."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PATH = ROOT / "scripts/_gen_pallava_01_03_content.py"

EXPANSIONS = {
    "02_cargo_for_java.json:1": (
        "A harbor dog wandered between stacks, nose lifting at pepper. Meera shooed it away from her bale "
        "and felt guilt double—lying to her father and guarding a lie from dogs. When Rajan called the noon "
        "recount, she answered each jar number from memory and prayed no one asked to see seven lifted."
    ),
    "02_cargo_for_java.json:2": (
        "At noon Rajan taught a younger loader how to read wax seals by sound—tap, listen, tap again. Meera "
        "watched and hated how simple honesty looked when someone else practiced it. When Vellan passed her "
        "stack he did not speak. The offer hung between bales like smoke, and rain made every path slick "
        "enough to slip from one choice into another."
    ),
    "02_cargo_for_java.json:3": (
        "Harbor boys played at counting pebbles near the stone. Meera wanted to trade places with any of them. "
        "Their worst mistake would not stain a guild name across the sea. She still hid jar seven at midday, "
        "and each hour of hiding made confession harder, as if the jar grew heavier with every false notch."
    ),
    "02_cargo_for_java.json:4": (
        "Rajan sent dock boys to halt loading until the stone record was clean. The outrigger rocked empty in "
        "the berth, sail still bundled, Java waiting beyond monsoon. Meera stood in pepper rain and understood "
        "confession had stopped one sin and started another kind of work—one that would be written where "
        "officers and buyers could read it."
    ),
    "02_cargo_for_java.json:5": (
        "Meera watched the hull take water and counted twenty-eight notches twice while Rajan watched her count. "
        "Fair wind filled the sail. The wake drew white. Short hold, honest mark, family name still breathing. "
        "She did not wave at the sailors. Waving felt like pretending the cost was only theirs."
    ),
    "02_cargo_for_java.json:6": (
        "By evening her voice was hoarse from numbers. Rajan checked her marks and corrected none. It was not "
        "forgiveness. It was the beginning of a month that would teach her what easy trust had cost. She slept "
        "with tally cords beside her mat and woke once in dark thinking she heard jar seven crack."
    ),
    "03_threads_for_kailasanatha.json:1": (
        "Devi built the fire while her hands shook. Steam rose from the heating pot and mixed with humid air "
        "until the courtyard felt like cloth itself—too full of water to hold shape. Kannamma set bowls in a "
        "row: rinse, fix, test. Each bowl was a step Devi had once skipped when luck carried color for her."
    ),
    "03_threads_for_kailasanatha.json:2": (
        "She rose before Kannamma and touched the line cloth again, hoping night had healed color. It had not. "
        "Humidity's print still showed, pale and accusing in first light. Devi wanted to scream at the sky. "
        "Instead she folded the cloth for river carry and let anger become arm strength."
    ),
    "03_threads_for_kailasanatha.json:3": (
        "Devi stirred the madder pot until her wrist burned. Each stir was a count against the steward's sandals "
        "on stone. When the test strip finally held even red, she wanted to run to the loom. Kannamma made her "
        "wait until the strip cooled, because heat lied about color the way pride lied about skill."
    ),
    "03_threads_for_kailasanatha.json:4": (
        "When bronze bells sounded again, closer, Devi's treadle faltered. Kannamma's foot stayed steady on the "
        "loom's brace bar. \"Bells call gods,\" she said. \"They do not weave for you.\" Devi matched the rhythm "
        "again and felt the border grow one honest row at a time, each pass securing the mend beneath."
    ),
    "03_threads_for_kailasanatha.json:5": (
        "Neighbors would not know the fee was cut. They would see cloth on poles and assume success. Devi "
        "understood the difference between what distance forgave and what household coins remembered. The steward "
        "had accepted her work for procession height, not for the close inspection she had feared and earned."
    ),
    "03_threads_for_kailasanatha.json:6": (
        "On the fourth day a strip held even blue without blotching. Kannamma nodded once. \"Again,\" she said. "
        "\"Once is luck. Twice is learning.\" Devi dipped again. The scrap took color clean. It was not festival "
        "cloth. It was proof she might earn the next commission when the steward returned to their lane."
    ),
    # second-pass padding for pages still under 620
    "02_cargo_for_java.json:2b": (
        "Meera copied freight marks until her knuckles whitened. Each correct jar felt like borrowed time. "
        "When the rain eased at last, sailors looked at the sky like men reading a palm leaf they could not quite trust."
    ),
    "02_cargo_for_java.json:3b": (
        "She told herself one more day of hiding would let her find better words. Better words did not come. "
        "Only Vellan's smile when he passed, and Rajan's seal pouch knocking against his hip like a small accusation."
    ),
    "02_cargo_for_java.json:5b": (
        "At the counting stone the officer read the shortage aloud to no one in particular, voice flat, seal stamp "
        "already drying. Meera listened to her own lie become public record and felt something in her chest loosen "
        "not into joy, but into the ugly relief of truth finally heavier than fear."
    ),
    "02_cargo_for_java.json:6b": (
        "On the sixth day of recounts she stopped flinching when carts groaned up from the sheds. Her stick moved "
        "steady. Rajan still checked every mark, but he no longer hovered. Trust, she learned, returned in notches, not speeches."
    ),
    "03_threads_for_kailasanatha.json:1b": (
        "While the heating pot steamed, Devi sorted warp threads by tension, finding two slack lines Kannamma made her "
        "retie before any dye touched festival cloth. Small work. Necessary work. The kind she had ignored when deadlines "
        "felt like excuses for speed."
    ),
    "03_threads_for_kailasanatha.json:2b": (
        "At the river bend Devi beat until her shoulders sang pain. Kannamma did not allow shortcuts even there—each rinse "
        "timed by breath, not panic. When they climbed back to the lane, temple runners shouted again that the steward might "
        "come with the first bronze roll, not after."
    ),
    "03_threads_for_kailasanatha.json:3b": (
        "Before dawn the field cloth was not perfect. A pale memory of blotching lingered near one edge—a humidity scar the "
        "re-dye could not fully erase. Kannamma touched it and said, \"Distance and honesty must carry what our vat cannot.\""
    ),
    "03_threads_for_kailasanatha.json:4b": (
        "She ate rice on a banana leaf without tasting festival sweets from the lane. Neighbors called that she should join "
        "procession practice. Kannamma answered for her: \"She practices here.\" Devi heard the refusal and bent again to the loom."
    ),
    "03_threads_for_kailasanatha.json:5b": (
        "Walking home, Devi counted coins in her head three times and still came up short one portion. The cloth on the pole "
        "looked splendid from the lane. Her pocket would feel the cut for weeks."
    ),
}


def wc(s: str) -> int:
    return len(re.findall(r"\b[\w']+\b", s))


def main() -> None:
    text = PATH.read_text()
    from scripts._gen_pallava_01_03_content import STORIES  # noqa

    for story in STORIES:
        for page in story["pages"]:
            for suffix in ("", "b"):
                key = f"{story['file']}:{page['number']}{suffix}"
                if key not in EXPANSIONS:
                    continue
                if wc(page["text"]) >= 620:
                    break
                add = EXPANSIONS[key]
                if add in page["text"]:
                    continue
                needle = f'_p({page["number"]}, """'
                file_marker = f'"file": "{story["file"]}"'
                file_pos = text.find(file_marker)
                start = text.find(needle, file_pos)
                close = text.find('""")', start + len(needle))
                if start == -1 or close == -1:
                    print(f"skip {key}: block not found")
                    continue
                text = text[:close] + "\n\n" + add + text[close:]
                print(f"padded {key}")
                # reload page text for next suffix check
                page["text"] = text[start + len(needle) : close] + "\n\n" + add

    PATH.write_text(text)
    print("done")


if __name__ == "__main__":
    main()
