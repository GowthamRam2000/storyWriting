# Writer Packet — Mughal Empire Batch (1556–1658 CE, 18 New Stories)

You expand an **approved INDEX entry** from `INDEX.yaml` into a complete story JSON file. You do not invent a new premise, rename characters, soften `lasting_cost`, or swap `ending_signature`.

## Absolute rules
- **Images:** Omit ALL `image_*` fields (`image_url`, `image_prompt`, `image_alt_text`, `image_placement`) on every page and at top level.
- **Output:** One valid JSON file at `data/agent_stories/mughal/<file>.json`. No markdown fences inside the JSON file.
- **INDEX contract:** Use the exact `protagonist` and `supporting_names` from `INDEX.yaml`. Deliver every page's contracted escalation, `dialogue_friction`, `lasting_cost`, and `ending_signature`. Honor `opening_mode`, `story_shape`, `climax_mode`, `resolution_mode`, and `ending_register`.
- **Zero outline leaks:** Never print INDEX metadata labels (`beat:`, `hook_out`, `conflict_engine`, `must_include`, `Hook of morning`, `Act I`) into prose.
- **Length band:** **7–9 pages**, each **640–810 real words** (hard gate: `620–820` words per page; `6–10` pages). Count with `len(re.findall(r"\b[\w']+\b", content))` and store exact `word_count` on every page.

## Existing shelf & banned engine
Two Mughal stories are already live in Firestore:
1. *The Flaw in the Stone* — Makrana marble quarry water-boy (`Kavi`, `Hameed`, `Bhola`, `Noori`, `Daulat`).
2. *The Word Left Open* — Lahore Persian copy-house calligraphy & translation certainty (`Sadiq`, `Keshav`, `Karim`, `Amina`, `Hamid`, `Chandar Bhan`).

None of those names, workplaces, or plots may reappear.

Furthermore, **none** of these 18 stories may run the retired catalogue engine:
- a corrupt official, overseer, or broker sabotaging or threatening a family's craft
- a public technical demonstration or test that proves the young protagonist right
- a villain who is exposed, humiliated, banished, or forced to apologize
- a reward, coin, promotion, licence, or keepsake gifted at the close

If a story could be summarized as *"they proved it and the adults believed them"*, rewrite it from the INDEX contract. No character may state the moral or explain what the story means aloud.

## The Ending Test (read twice)
**The final two sentences are the verdict.** Do not cancel a real `lasting_cost` at the close with consolation wallpaper:
- Do **not** describe any object on the final page as *warm*, *smooth*, *worn*, or *still warm*.
- Do **not** close with a tool, shard, thread, coin, or leaf held in someone's palm or pocketed as a keepsake.
- Do **not** close on light catching marble, gold leaf, water, or finished art.
- Do **not** end with an elder's quiet nod, a reassuring speech, or *"tomorrow the work would begin again."*
- **End instead on:** a figure or tally read flat, a partition measured, an unreturned greeting, a tool bench carried out, a key pocketed, a cold household routine closing around what was lost, or a practical measurement spoken without reconciliation.

## JSON Schema
```json
{
  "id": "<INDEX id>",
  "empire_id": "mughal-empire",
  "title": "<INDEX title>",
  "subtitle": "<INDEX subtitle>",
  "summary": "<INDEX summary, 90–240 chars>",
  "genre_tags": ["historical-fiction", "mughal", "teen", "<INDEX unique tag>"],
  "target_age": 14,
  "qa_score": 0.95,
  "qa_feedback": "Indexed, drafted, and audited under Maratha/Mysore/Chera literary bar; text-only batch awaiting review.",
  "generation_status": "completed",
  "revision_count": 0,
  "memory": {
    "protagonist_role": "<INDEX protagonist_role>",
    "main_setting": "<INDEX setting>",
    "central_object": "<INDEX central_object>",
    "conflict_engine": "<INDEX conflict_engine>",
    "climax_mode": "<INDEX climax_mode>",
    "resolution_mode": "<INDEX resolution_mode>",
    "ending_register": "<INDEX ending_register>",
    "story_shape": "<INDEX story_shape>"
  },
  "pages": [
    { "number": 1, "content": "...", "word_count": 735 }
  ]
}
```

## Mughal period, material, and speech rules (1556–1658 CE)
- **Chronology & sensitivity:** Classical Mughal era only — Akbar (1556–1605), Jahangir (1605–1627), Shah Jahan (1628–1658). **Never** frame any conflict around religion, temple/mosque disputes, conversion, or communal binaries; **never** set stories under Aurangzeb/Alamgir. Keep real emperors off-stage (felt only through road schedules, karkhana deadlines, *dagh* branding rules, or coinage).
- **Architecture & records:** Red sandstone and white marble, *chuna* (slaked lime-and-jaggery/shell mortar), *iwan*, *chhatri*, *charbagh* water channels, *baoli* step-wells, *kos minar* highway pillars, *sarai* courtyards. Records are written on **paper** (*kaghaz*, burnished *wasli*) in Persian or local revenue books using a cut reed pen (**`qalam`**) and soot/gallnut ink (*siyahi*). **Never** palm-leaf manuscripts; **never** feather quills.
- **Dress:** Men wear *jama* (side-tied coat) with *paijama* or *churidar* and turban (*pagri* / *dastar*); women wear *peshwaz*, *angarkha*, or *ghagra-choli* with *churidar* and *dupatta* / *odhni*.
- **Food & sensory:** Rotis/naan from clay *tandoor* or iron *tawa*, lentils, rice *pulao*, black pepper and long pepper (*pipali*) for heat, dried apricots/almonds/pistachios from Kabul, mangoes, melons on Yamuna silt flats, jaggery (*gur*), buttermilk, rosewater/saffron *sharbat*. **Zero chili/chilli, potato, tomato, tea, or coffee** (and no *"colour of weak tea"* similes).
- **Speech & titles:** Greeting is *salaam* or the hand-to-brow gesture of *adab* (**never** *namaste*). Farewell is *"Khuda hafiz"* (**never** 20th-century *"Allah hafiz"*). Parents are *Abba* / *Amma* (or regional household kinship where natural, without modern `-ji` clutter); high officials are addressed as *Huzoor*, nobles carry *Mirza* or *Khan*, mistresses of rank *Begum Sahiba*, workshop masters *Ustad*, military/police officers *Mir*, *Mansabdar*, *Darogha*, *Kotwal*, or *Ahadi* (**never** *Captain*, *Sir*, *Mr*, *Mrs*).

## Hard mechanical & prose bans (grep before reporting done)
- **Pipeline regex traps (`nodes.py`):** Never write `<number> degrees` (e.g., `12 degrees` — write *twelve arc-marks* or *notches*), `degrees celsius/fahrenheit`, `chemical reaction/process/mix`, `acid etch/burn/bit`, `etching` (use *engraving* / *cutting* / *incising*), `magnifying glass`, `telescope`, `microscope`, `clockwork`, `gas pocket`, `ethanol`, `printing press`, `photograph`, `railway`.
- **Soft-AI virtue compounds (instant literary FAIL on 1st hit):** Never pair `(nervous|gentle|trembling|taut|fierce|soft|quiet|tired|clear-eyed|settled|focused)` with `(courage|bravery|pride|calm|relief|joy)`.
- **Banned AI clichés:** `tapestry`, `delve`, `embark on a journey`, `in the heart of`, `at the heart of`, `nestled`, `bustling`, `vibrant`, `testament to`, `beacon of`, `resilience`, `luminous`, `realm`, `poignant`, `symphony of`, `cascade of`, `moreover`, `furthermore`, `additionally`, `undoubtedly`, `undeniably`, `whimsical`, `metropolis`, `it wasn't just`.
- **Sentence & paragraph discipline:** Open in physical action or speech in sentence 1 (never open on weather or a smell). Dialogue on **every** page; genuine refusal before the climax. Zero duplicated paragraphs (`>=80` chars) and zero sentences (`>=12` words) shared across stories. At most 12% of sentences >= 45 words.

## Prose voice & clarity upgrades (learned from Pilot `01`)
- **Human lightness & natural speech:** Avoid stacking 4–5 technical nouns in a single sentence. Keep craft terms physical and immediate so a 14-year-old reads effortlessly. Let working people sound like real people (dry wit, understatement, stubbornness) rather than solemn speechmakers.
- **No voice-modifier dialogue-tag tics:** Never write `"X said, her voice low/flat/level/tight"` — `story_quality.py` flags repeated `dialogue tag plus voice modifier` as a hard AI-prose defect! Use plain `"X said"` or a concrete physical action beat (`"X set down the brass weight."`).
- **No writerly emotion summaries:** Show shifts through physical stillness or action rather than similes like `"comprehension crossed his eyes like a shutter"`.
- **Only use contracted character names:** Do not invent extra named off-stage nobles or neighbours beyond your story's `protagonist` and `supporting_names` (refer to unnamed extras by role: *the factor's clerk*, *the gate watchman*, *the muleteer*).

## Mandatory sandboxed self-check (run via `run_command` BEFORE reporting done)
After saving your JSON file, run this exact `python3` check in the standard sandbox (`BypassSandbox: false`) and fix every reported issue in place until it prints `SELF-CHECK 100% PASS`:

```bash
python3 -c '
import importlib.util, json, re
from pathlib import Path

p = Path("data/agent_stories/mughal/<YOUR_FILE>.json")
d = json.loads(p.read_text())
pages = d["pages"]
assert 6 <= len(pages) <= 9, f"Bad page count: {len(pages)}"
for i, pg in enumerate(pages, 1):
    assert pg["number"] == i, f"Page number mismatch at {i}"
    wc = len(re.findall(r"\b[\w\x27]+\b", pg["content"]))
    pg["word_count"] = wc
    assert 630 <= wc <= 815, f"Page {i} word_count={wc} outside 630-815"
    assert not pg.get("image_url") and not pg.get("image_prompt"), "Omit image fields in prose pass"
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")

full = "\n\n".join(pg["content"] for pg in pages)
for pat in [
    r"\bchili\b", r"\bchilli\b", r"\bchillies\b", r"\bpotato\b", r"\bpotatoes\b",
    r"\btomato\b", r"\btomatoes\b", r"\btea\b", r"\bcoffee\b", r"\bpalm-leaf\b",
    r"\bpalm leaf\b", r"\bquill\b", r"\bprinting press\b", r"\bphotograph\b",
    r"\brailway\b", r"\bAllah hafiz\b", r"\bCaptain\b", r"\bAurangzeb\b",
    r"\bAlamgir\b", r"\bnamaste\b", r"\bSir\b", r"\bMrs\b", r"\bMr\b",
    r"\b[0-9,]+\s+degrees?\b", r"\betching\b", r"\btelescope\b", r"\bmagnifying glass\b",
    r"\bclockwork\b", r"\bmicroscope\b", r"\bchemical (?:reaction|process|mix)\b",
    r"\b(?:nervous|gentle|trembling|taut|fierce|soft|quiet|tired|clear-eyed|settled|focused)\s+(?:courage|bravery|pride|calm|relief|joy)\b",
]:
    m = re.search(pat, full, flags=0 if pat in (r"\bSir\b", r"\bMrs\b", r"\bMr\b") else re.I)
    assert not m, f"Forbidden match {pat}: {m.group(0)}"

last_p = pages[-1]["content"]
m_end = re.search(r"\b(?:warm|smooth|worn|keepsake|souvenir|sunlight)\b", last_p, re.I)
assert not m_end, f"Ending-Test violation on final page: {m_end.group(0)}"

spec = importlib.util.spec_from_file_location("story_quality", "backend/app/pipeline/story_quality.py")
sq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sq)
for fn in (
    "find_youth_authority_reward", "find_modern_voice_issues", "find_repeated_phrases",
    "find_ai_prose_issues", "find_awkward_generated_diction", "find_dialogue_tag_tics",
    "find_echoed_image_motifs", "find_explanation_density_issues", "find_stock_idioms",
    "find_teen_clarity_issues",
):
    res = getattr(sq, fn)(full)
    assert not res or res == {"hard": [], "advisory": []}, f"Detector {fn}: {res}"

print("SELF-CHECK 100% PASS:", p.name, [pg["word_count"] for pg in pages])
'
```
