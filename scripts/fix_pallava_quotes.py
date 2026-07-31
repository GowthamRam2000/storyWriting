#!/usr/bin/env python3
"""Surgical dialogue quote repair for Pallava R9 failures."""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def wc(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def apply_replacements(content: str, replacements: list[tuple[str, str]], *, required: bool = True) -> str:
    for old, new in replacements:
        if old not in content:
            if required:
                raise ValueError(f"Missing expected text: {old[:80]!r}...")
            continue
        content = content.replace(old, new, 1)
    return content


def fix_file_10(pages: list[dict]) -> list[dict]:
    fixes = {
        1: [
            (
                '"Girl watches cows for temple errands," Vanathi said. Malai acts like them." She pointed',
                '"Girl watches cows for temple errands. Malai acts like them," Vanathi said. She pointed',
            ),
            (
                '"Carriers carry. Keepers keep." "Keepers read wrong."',
                '"Carriers carry. Keepers keep," Senthan said. "Keepers read wrong," Vanathi said.',
            ),
            (
                '"Willful." "Thirsty," Vanathi said, louder now.',
                '"Willful," Senthan muttered. "Thirsty," Vanathi said, louder now.',
            ),
            (
                '"Girl tends pots." "Girl watches cows for temple errands.',
                '"Girl tends pots," Iyah said. "Girl watches cows for temple errands," Vanathi said.',
            ),
            (
                'keepers\' time." "No striking," Iyah called. "Care, not punishment."',
                'keepers\' time," Iyah said. "No striking. Care, not punishment," he called.',
            ),
            (
                '"If he drinks, coincidence." "If he drinks, record it," Iyah said.',
                '"If he drinks, coincidence," Senthan muttered. "If he drinks, record it," Iyah said.',
            ),
        ],
        2: [
            (
                '"Officers decide." "Officers wrote one swallow," Vanathi said.',
                '"Officers decide," Devaki said. "Officers wrote one swallow," Vanathi said.',
            ),
            (
                '"Name and task." "Vanathi, water carrier.',
                '"Name and task," Iyah said. "Vanathi, water carrier.',
            ),
            (
                '"One trial satisfied." "One swallow satisfied your ledger," Vanathi said, then feared she had gone too far.',
                '"One trial satisfied," Iyah said. "One swallow satisfied your ledger," Vanathi said, then feared she had gone too far.',
            ),
            (
                'carriers and keepers both." "Labor costs less than a lame giant on the road to Kanchipuram," Devaki said from behind Vanathi, having followed silent.',
                'carriers and keepers both," Iyah said. "Labor costs less than a lame giant on the road to Kanchipuram," Devaki said from behind Vanathi, having followed silent.',
            ),
            (
                '"Yes, ayya." "Extra jars if he does." "Yes, ayya." No promise of lighter wood.',
                '"Yes, ayya," Vanathi said. "Extra jars if he does," Iyah said. "Yes, ayya," Vanathi said again. No promise of lighter wood.',
            ),
        ],
        3: [
            (
                'break it out of them." "Means he was hot," Vanathi said.',
                'break it out of them," Senthan said to Kesavan. "Means he was hot," Vanathi said.',
            ),
            (
                'Two drank in open yard." "One died on the road," Iyah said from the ledger stool.',
                'Two drank in open yard," Senthan said. "One died on the road," Iyah said from the ledger stool.',
            ),
            (
                'thirst before noon?" "I want my name where keepers belong," Senthan said.',
                'thirst before noon?" Iyah asked. "I want my name where keepers belong," Senthan said.',
            ),
            (
                'carrier\'s water line." "Carriers haul what keepers need poured." Iyah snapped the leaf shut.',
                'carrier\'s water line," Senthan said. "Carriers haul what keepers need poured," Iyah snapped. He snapped the leaf shut.',
            ),
            (
                'drinks the same way." "Watch the fourth giant\'s feet," she said.',
                'drinks the same way," Senthan muttered. "Watch the fourth giant\'s feet," she said.',
            ),
        ],
        4: [
            (
                '"Does not mean officers will say it at muster." "I heard you say it," she replied.',
                '"Does not mean officers will say it at muster," he added. "I heard you say it," she replied.',
            ),
        ],
        5: [
            (
                'Same rule. Same weight." "That is two troughs," Devaki said from the washing line, hands still in rinse water.',
                'Same rule. Same weight," Iyah said. "That is two troughs," Devaki said from the washing line, hands still in rinse water.',
            ),
            (
                '"Glad and sore." "Pick one," Devaki said. "Sore lasts longer." "Both last," Vanathi said.',
                '"Glad and sore," Vanathi said. "Pick one. Sore lasts longer," Devaki said. "Both last," Vanathi said.',
            ),
        ],
    }
    for page in pages:
        n = page["number"]
        if n in fixes:
            page["content"] = apply_replacements(page["content"], fixes[n], required=False)
            page["word_count"] = wc(page["content"])
    return pages


def fix_file_12(pages: list[dict]) -> list[dict]:
    fixes = {
        1: [
            (
                'Cambodia never knows." "No swap," Sendhil said, and set the stone in his honest pile.',
                'Cambodia never knows." Chinna whispered. "No swap," Sendhil said, and set the stone in his honest pile.',
            ),
            (
                'I second-count before clay." "I counted twice—" "Then a third time will bore you less than a wrong crate."',
                'I second-count before clay," Harini amma said. "I counted twice—" Sendhil began. "Then a third time will bore you less than a wrong crate," she finished.',
            ),
            (
                '"Fast mistakes." "Counted hands," Sendhil replied, and swept his pile back to recount, jaw tight.',
                '"Fast mistakes," Chinna said from his mat. "Counted hands," Sendhil replied, and swept his pile back to recount, jaw tight.',
            ),
            (
                '"Second count first." "I counted twice." "Then count again where I can see."',
                '"Second count first," Harini said. "I counted twice," Sendhil said. "Then count again where I can see," she replied.',
            ),
        ],
        2: [
            (
                '"Your eye is wrong." "My eye counts." "Take it back, then."',
                '"Your eye is wrong," Chinna snatched the stone back and said. "My eye counts," Sendhil replied. "Take it back, then," Chinna said.',
            ),
            (
                '"Sendhil bundle—hold row ready?" "Almost, ayya," Sendhil said, too quick.',
                '"Sendhil bundle—hold row ready?" Duraisamy called across the yard. "Almost, ayya," Sendhil said, too quick.',
            ),
        ],
        3: [
            (
                '"Wait." Duraisamy looked up. "What?" "Nothing, ayya. Rope caught."',
                '"Wait," Sendhil said. Duraisamy looked up. "What?" "Nothing, ayya. Rope caught," Sendhil lied.',
            ),
            (
                '"Seal break costs tide." "Guild breaks seal on cause," Harini said without looking up from her strip.',
                '"Seal break costs tide," Duraisamy said, voice flat. "Guild breaks seal on cause," Harini said without looking up from her strip.',
            ),
        ],
        4: [
            (
                'slosh wax. "Sealed." "I know." Sendhil opened his fist.',
                'slosh wax. "Sealed," Duraisamy said. "I know," Sendhil said. He opened his fist.',
            ),
            (
                '"Count aloud." "One. Two. Three." Sendhil\'s voice held on the numbers if not on his face.',
                '"Count aloud," Harini said. "One. Two. Three," Sendhil said, voice holding on the numbers if not on his face.',
            ),
        ],
        6: [
            (
                '"Not my mood. Rule." "Beside you, amma." "Aloud." "Aloud." Chinna worked the distant garnet table',
                '"Not my mood. Rule," she said. "Beside you, amma," Sendhil said. "Aloud," she said. "Aloud," he answered. Chinna worked the distant garnet table',
            ),
        ],
    }
    for page in pages:
        n = page["number"]
        if n in fixes:
            page["content"] = apply_replacements(page["content"], fixes[n], required=False)
            page["word_count"] = wc(page["content"])
    return pages


def fix_file_18(pages: list[dict]) -> list[dict]:
    fixes = {
        1: [
            (
                'Oil light, not heavy." "Procession hour does not dry." Ayyanar lifted the stick.',
                'Oil light, not heavy," Pazhani said. "Procession hour does not dry," Ayyanar said. He lifted the stick.',
            ),
            (
                'quadrant. Now." "Ayyanar anna, damp under rim—" "Anna does not delay cart for your caution."',
                'quadrant. Now," Ayyanar said. "Ayyanar anna, damp under rim—" Pazhani began. "Anna does not delay cart for your caution," Ayyanar said.',
            ),
            (
                '"I heard it." "Heard fear," Ayyanar snapped. "Hit again." "I will not split for pride," Pazhani said.',
                '"I heard it," Pachai said. "Heard fear," Ayyanar snapped. "Hit again." "I will not split for pride," Pazhani said.',
            ),
            (
                '"Procession at dawn." "Procession needs skin," Pachai said. "Procession needs beat," Ayyanar countered, voice losing some thunder.',
                '"Procession at dawn," Ayyanar said. "Procession needs skin," Pachai said. "Procession needs beat," Ayyanar countered, voice losing some thunder.',
            ),
            (
                'Crack says otherwise." "Fix," Ayyanar said to Pazhani. Not apology. Command.',
                'Crack says otherwise," Sudha said. "Fix," Ayyanar said to Pazhani. Not apology. Command.',
            ),
        ],
        2: [
            (
                'hard at dawn." "Soft beat shames deity cart," Ayyanar said. "Silent drum shames louder." Pachai crossed arms. "I will not play lead on splitting hide. Ayyanar\'s jaw worked.',
                'hard at dawn," Pachai said. "Soft beat shames deity cart," Ayyanar said. "Silent drum shames louder." Pachai crossed arms. "I will not play lead on splitting hide," he said. Ayyanar\'s jaw worked.',
            ),
            (
                '"I teach hold." "You taught split." Pachai did not look away.',
                '"I teach hold," Ayyanar said. "You taught split," Pachai said. He did not look away.',
            ),
            (
                'only until dry." "Hours," Ayyanar said. "Hours or silence." Ayyanar looked at procession',
                'only until dry," Pazhani said. "Hours," Ayyanar said. "Hours or silence." Ayyanar looked at procession',
            ),
            (
                '"Priest will—" "Priest will hear crack if we march," Sudha said.',
                '"Priest will—" Ayyanar began. "Priest will hear crack if we march," Sudha said.',
            ),
        ],
        3: [
            (
                'after quick lace." "Hard strikes split," Pazhani said. "Soft strikes split procession pride." "Procession pride is not hide truth."',
                'after quick lace," Ayyanar said. "Hard strikes split," Pazhani said. "Soft strikes split procession pride," Ayyanar said. "Procession pride is not hide truth," Pazhani replied.',
            ),
            (
                'and lecture me?" "I obeyed once. Not again." Pazhani\'s hands stayed on laces, not yielding.',
                'and lecture me?" Ayyanar said. "I obeyed once. Not again," Pazhani said. His hands stayed on laces, not yielding.',
            ),
            (
                '"Clerk poetry." "Clerk survival." Sudha looked at Ayyanar.',
                '"Clerk poetry," Ayyanar snorted. "Clerk survival," Sudha said. She looked at Ayyanar.',
            ),
            (
                'not sun bake." "No wrap delay," Ayyanar began. Sudha raised palm leaf.',
                'not sun bake," Pazhani said. "No wrap delay," Ayyanar began. Sudha raised palm leaf.',
            ),
            (
                '"Not twelve." "Not ten," Pazhani answered. Discipline replacing pride.',
                '"Not twelve," Pachai said. "Not ten," Pazhani answered. Discipline replacing pride.',
            ),
        ],
        4: [
            (
                'lane opens." "Unwrap and soft proof," Pazhani said. "Hard after sun on south." "Sun is procession." "Procession on split is funeral pace."',
                'lane opens," Ayyanar said. "Unwrap and soft proof," Pazhani said. "Hard after sun on south," Ayyanar said. "Sun is procession," Pazhani replied. "Procession on split is funeral pace," he added.',
            ),
            (
                'like reader." "Wrap-tender keeps beat," Sudha said.',
                'like reader," Ayyanar said. "Wrap-tender keeps beat," Sudha said.',
            ),
            (
                '"I lead drum line." "You lead line." Sudha tapped the chalk.',
                '"I lead drum line," Ayyanar said. "You lead line," Sudha said. She tapped the chalk.',
            ),
            (
                'one damp eve." "You refused delay." Sudha\'s voice flat.',
                'one damp eve," Ayyanar said. "You refused delay," Sudha said, voice flat.',
            ),
        ],
        6: [
            (
                'not sun bake." "Fix log, not just hide." "I fix both." Torches lit along the tent rope',
                'not sun bake," Pazhani wrote. "Fix log, not just hide," Ayyanar said. "I fix both," Pazhani replied. Torches lit along the tent rope',
            ),
            (
                '"Your cloth held south." "Cloth holds until damp wins," Pazhani said.',
                '"Your cloth held south," Pachai said between beats. "Cloth holds until damp wins," Pazhani said.',
            ),
            (
                '"I will tend." "Tend is not lead." "I know." Ayyanar walked on toward committee fire.',
                '"I will tend," Pazhani said. "Tend is not lead," Ayyanar said. "I know," Pazhani replied. Ayyanar walked on toward committee fire.',
            ),
        ],
    }
    for page in pages:
        n = page["number"]
        if n in fixes:
            page["content"] = apply_replacements(page["content"], fixes[n], required=False)
            page["word_count"] = wc(page["content"])
    return pages


def fix_file_19(pages: list[dict]) -> list[dict]:
    fixes = {
        1: [
            (
                'We are late already." "His voice is not a measure." Karthik pulled the grower tally slate',
                'We are late already," Amudha said. "His voice is not a measure," Karthik said. He pulled the grower tally slate',
            ),
            (
                '"Let him finish count." "He can finish on the roll," Veeramani replied.',
                '"Let him finish count," Natarajan said. "He can finish on the roll," Veeramani replied.',
            ),
            (
                'if you lecture me." "She lectures correct," Natarajan said, quiet.',
                'if you lecture me," Veeramani said. "She lectures correct," Natarajan said, quiet.',
            ),
        ],
        2: [
            (
                'on the load at dawn." "They are on the load now. Count again if your eyes need schooling."',
                'on the load at dawn," Karthik said. "They are on the load now. Count again if your eyes need schooling," Veeramani said.',
            ),
            (
                'count while we roll." "Guild rule allows reweigh at the mile marker." "Guild rule allows me to hire other packers."',
                'count while we roll," Veeramani said. "Guild rule allows reweigh at the mile marker," Karthik said. "Guild rule allows me to hire other packers," Veeramani snapped.',
            ),
        ],
        3: [
            (
                'than stripe, boy." "I stop a false count." Karthik pointed at the granite marker.',
                'than stripe, boy," Veeramani said. "I stop a false count," Karthik said. He pointed at the granite marker.',
            ),
            (
                'from guild purse." "Proves wrong or proves ghost," Karthik said. "Unload."',
                'from guild purse," Veeramani said. "Proves wrong or proves ghost," Karthik said. "Unload," Natarajan said.',
            ),
            (
                'I fixed." "You fixed with your shed leaves," Karthik said.',
                'I fixed," Veeramani replied. "You fixed with your shed leaves," Karthik said.',
            ),
            (
                'road eats cost." "I play count," Karthik said. "Stone proves it."',
                'road eats cost," Veeramani said. "I play count," Karthik said. "Stone proves it," he added.',
            ),
            (
                'not shed." "I refuse—" Veeramani began. "You refuse, growers hear," Natarajan said.',
                'not shed," Natarajan said. "I refuse—" Veeramani began. "You refuse, growers hear," Natarajan said.',
            ),
            (
                'packers if wrong." "Stop-time on you if ghosts," Karthik replied.',
                'packers if wrong," Veeramani said. "Stop-time on you if ghosts," Karthik replied.',
            ),
            (
                '"Reload. Now." "Shortfall paid first," the supplier said.',
                '"Reload. Now," Veeramani said. "Shortfall paid first," the supplier said.',
            ),
        ],
        4: [
            (
                '"The count was false." "The count is fixed. The delay is also fixed." Natarajan held up the stripe cloth.',
                '"The count was false," Karthik said. "The count is fixed. The delay is also fixed," Natarajan said. He held up the stripe cloth.',
            ),
            (
                'Stripe comes off." "I would stop again," Karthik said. "I know." Natarajan\'s voice was not cruel, only flat.',
                'Stripe comes off," Natarajan said. "I would stop again," Karthik said. "I know," Natarajan replied, voice not cruel, only flat.',
            ),
            (
                'Truth on the slate." "My slope trusts the mark again because you stopped roll," he said. "Merchant will hate you longer than harvest." "Harvest is enough," Karthik replied. Natarajan listened without comment, stripe cloth folded in his belt. Cart delay sat on the ledger now—half day, ox feed, driver wage argued later at guild. Honest count recorded at the reweigh stone; merchant shortfall paid in copper; Karthik\'s stripe sewn over on the vest where thread crosses showed any packer who looked close. The capital road did not care about justice, only what rolled. Today what rolled was true bundles, late wheels, and a boy walking tail until the moon turned.',
                'Truth on the slate. The upland supplier clasped Karthik\'s shoulder once—hard, brief. "My slope trusts the mark again because you stopped roll," he said. "Merchant will hate you longer than harvest." "Harvest is enough," Karthik replied. Natarajan listened without comment, stripe cloth folded in his belt. Cart delay sat on the ledger now—half day, ox feed, driver wage argued later at guild. The capital road did not care about justice, only what rolled. Today what rolled was true bundles, late wheels, and a boy walking tail until the moon turned.',
            ),
        ],
        5: [
            (
                'until month ends." "I know." "I refuse front-stack duty for you until month ends," she said, not looking at him.',
                'until month ends," Amudha said. "I know," Karthik said. "I refuse front-stack duty for you until month ends," she said, not looking at him.',
            ),
            (
                'feel sorry." "I do not feel sorry." "Good. Move faster anyway."',
                'feel sorry," Amudha said. "I do not feel sorry," Karthik said. "Good. Move faster anyway," she added.',
            ),
            (
                'honest count." "He will not forget," Karthik said. "No. You still stop ghosts."',
                'honest count," Natarajan said quietly. "He will not forget," Karthik said. "No. You still stop ghosts," Natarajan replied.',
            ),
            (
                'Natarajan said so." "Late packs ride true," Karthik answered.',
                'Natarajan said so," Amudha called from front stack. "Late packs ride true," Karthik answered.',
            ),
        ],
        6: [
            (
                'until new moon." "I know." "Good. Know louder next time." On the last tail day,',
                'until new moon," Natarajan said. "I know," Karthik said. "Good. Know louder next time," Natarajan added. On the last tail day,',
            ),
            (
                'council votes." "Tail made him fast," she said. "Do not ruin it."',
                'council votes," Natarajan said. Amudha added, "Tail made him fast. Do not ruin it."',
            ),
        ],
    }
    for page in pages:
        n = page["number"]
        if n in fixes:
            page["content"] = apply_replacements(page["content"], fixes[n], required=False)
            page["word_count"] = wc(page["content"])
    return pages


def validate(content: str) -> dict:
    return {
        "quotes_even": content.count('"') % 2 == 0,
        "quote_count": content.count('"'),
        "empty_q": content.count('" "'),
        "mangled": len(
            re.findall(
                r'" [A-Za-z][^"]*?(?:said|replied|whispered|snapped|called|muttered|began|countered|agreed|continued|asked|answered|shouted|spoke)\.',
                content,
            )
        ),
        "word_count": wc(content),
    }


def process(path: Path, fixer) -> dict:
    data = json.loads(path.read_text())
    before = {p["number"]: validate(p["content"]) for p in data["pages"]}
    data["pages"] = fixer(data["pages"])
    after = {p["number"]: validate(p["content"]) for p in data["pages"]}
    for p in data["pages"]:
        p["word_count"] = wc(p["content"])
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return {"before": before, "after": after, "touched": [n for n in before if before[n] != after[n] or before[n]["empty_q"] or not before[n]["quotes_even"]]}


def main():
    jobs = [
        (REPO / "data/agent_stories/pallava/10_elephant_shade.json", fix_file_10),
        (REPO / "data/agent_stories/pallava/12_garnet_road_cambodia.json", fix_file_12),
        (REPO / "data/agent_stories/pallava/18_parai_split_hide.json", fix_file_18),
        (REPO / "data/agent_stories/pallava/19_betel_bundle_count.json", fix_file_19),
    ]
    results = {}
    for path, fixer in jobs:
        results[path.name] = process(path, fixer)
    print(json.dumps(results, indent=2))
    # self-check
    print("\n=== SELF-CHECK ===")
    for path, _ in jobs:
        data = json.loads(path.read_text())
        print(f"\n{path.name}:")
        for p in data["pages"]:
            v = validate(p["content"])
            flags = []
            if not v["quotes_even"]:
                flags.append("ODD")
            if v["empty_q"]:
                flags.append(f'emptyQ={v["empty_q"]}')
            if v["mangled"]:
                flags.append(f'mangled={v["mangled"]}')
            if v["word_count"] < 620 or v["word_count"] > 820:
                flags.append(f'wc={v["word_count"]}')
            status = "PASS" if not flags else "FAIL " + ", ".join(flags)
            print(f"  p{p['number']}: quotes={v['quote_count']} wc={v['word_count']} {status}")


if __name__ == "__main__":
    main()
