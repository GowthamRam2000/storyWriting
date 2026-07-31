# Writer packet — Rashtrakuta batch (Deccan, 753–982 CE)

You expand an **approved INDEX entry** from `INDEX.yaml` into story JSON. You do not invent a new premise, rename characters, or change the ending.

## Absolute rules
- Images: omit ALL `image_*` fields on every page.
- Output one valid JSON file per story at the path given in your handoff. No markdown fences inside the file.
- **INDEX fidelity:** use INDEX `protagonist` and `supporting_names` exactly. Deliver `dialogue_friction`, `ending_signature`, and `lasting_cost`. Honor `opening_mode`, `story_shape`, `climax_mode`, `resolution_mode`, `ending_register`.
- Never paste INDEX labels into prose (`conflict_engine`, `beat:`, `opening_mode`, `story_shape`, etc.).
- Do not read other empires' story folders, `backend/app/pipeline/story_quality.py`, `scripts/gate_agent_stories.py`, or any file beyond the three named in your handoff. Do not publish to Firestore. Do not use any advisor tool.
- **Save the file before you verify it.** Write the JSON to disk first, then run the self-check below and fix in place.

## Content policy (STRICT — secular craft framing)
This empire is famous for the rock-cut halls at Ellora. They stay in the pack **as a worksite**.

- **Write the labour, never the worship.** Measuring down from the cliff top, the order of cuts, hanging scaffolds, rubble haulage, water for the gangs, chisel tempering, a flaw in the basalt, a wage tally, an injury, a mistake that cannot be undone because stone is subtractive.
- **Never on the page:** prayer, ritual, chanting, deities by name or description, priests, monks, nuns, alms, pilgrimage, devotion, offerings, festivals framed religiously, "sacred", "holy", "blessed", "shrine". Never say what a carved figure depicts.
- The copying school is a **school**: novices learn letters, ruling, ink, and accuracy. What they copy is grammar, poetry, arithmetic, or land records — never scripture. The trade-route lodging is an **inn**.
- **No real historical figures**, ever — no rulers, no poets, no named court celebrities. Era texture only ("the court", "the king's road", "a royal order", "the Amatya's clerk"), always unnamed as a person.
- **No war politics, no caste or varna language, no communal framing.** Conflicts are craft, weather, water, trade, family, animals, measurement, error, and injury.
- A harvest meal, an oil lamp, a market day, a work chant that is just a rhythm for hauling — all fine.

## Audience: age 14 (teen 12–16)
- Real costs that stay: debts, injuries that don't fully heal, orders lost, seasons that fail, credit taken by someone else. No tidy consolation.
- Ambiguity is allowed and wanted: adults can be right and unkind, or kind and wrong. Rivals stay rivals who cooperate; they do not become friends.
- Show emotion through action, body, and speech. **No moralizing sentence anywhere** — the reader assembles the lesson.
- Sentences may run longer than a younger book's, but every page must move the plot.

## Schema (per story JSON)
```json
{
  "id": "<INDEX id>", "empire_id": "rashtrakuta-empire",
  "title": "<INDEX title>", "subtitle": "<INDEX subtitle>",
  "summary": "<INDEX summary, 80–220 chars>",
  "genre_tags": ["historical-fiction", "rashtrakuta", "teen", "<INDEX unique tag>"],
  "target_age": 14, "qa_score": 0.93,
  "qa_feedback": "Indexed by Claude Opus 5; prose by Claude Sonnet 5; pending review",
  "generation_status": "published", "revision_count": 0,
  "memory": { "protagonist_role": "…", "main_setting": "…", "central_object": "…",
    "conflict_engine": "<INDEX conflict_engine>", "climax_mode": "<INDEX climax_mode>",
    "resolution_mode": "<INDEX resolution_mode>", "ending_register": "<INDEX ending_register>",
    "story_shape": "<INDEX story_shape>" },
  "pages": [ { "number": 1, "content": "…", "word_count": 700 } ]
}
```
- **6–10 pages**, each **620–820 real words** (count them; set `word_count` accurately). Choose the page count that serves the INDEX `story_shape` — a single-day story may earn 6, a season arc or journey may earn 8–10. Never pad to reach a count; never compress the climax to fit one.
- Page numbers run 1..N with no gaps. `reviews` will be added later by other agents; leave it out.

## Craft bar (Gupta-grade)
- Open per `opening_mode` and be in conflict or motion within 3 sentences. Never open on a smell. Never open with: *once upon a time, long ago, this is a story, our story begins, in the ancient, in a land*.
- Dialogue friction: someone refuses, disputes, or withholds — on the page, in speech, by page 3.
- Middle pages escalate; never re-teach an earlier page's lesson. The final page lands `ending_signature` and a visible `lasting_cost`.
- Name emotions rarely; enact them instead. **No soft-AI emotion compounds** — focused calm, quiet pride, tired pride, settled pride, trembling courage, taut bravery, fierce relief, clear-eyed pride, and anything of that shape.
- No paragraph appears twice. **No sentence is shared with another story in this pack.** Narration one-liners belong inside paragraphs; a single-sentence paragraph is reserved for a true dramatic beat (max ~2 per page).
- **The last page must be at least half in scene.** A specific hour, a specific place, present action, and at least one exchange of speech. Do not close the story by summarising what happened over the following weeks — dramatise one concrete moment and let the consequences show inside it. This is the single most common failure in this pack: an excellent story that dissolves into narrated epilogue on its final page.
- **Sentence length discipline.** Keep sentences under about 45 words. If a sentence carries three or more clauses strung on "and", break it. Every page should contain some short sentences; a page of uniformly long periodic sentences reads as machine-generated however good the detail is.
- **Dialogue density:** every page needs speech on it. A page with no one talking is a page of summary.

## Period texture (from the fact sheet — use THIS story's `period_anchors` first)
- **Place:** Deccan plateau, black cotton soil, basalt escarpments, Godavari and Krishna rivers, irrigation tanks, Manyakheta and the cart road west to the ports.
- **Stone work:** cut downward from the cliff top, so a ceiling is finished before its floor exists; trenches on three sides to free a mass; iron points for roughing and flats for dressing; chisels re-tempered daily at a charcoal fire; basalt splits on hidden flaws with no warning; rubble out in cane baskets. Corbelled roofs and pillars — **no arch, no vault, no dome**.
- **Writing:** palm leaf boiled, dried, ruled, incised with an iron stylus, lampblack rubbed into the cuts. **No paper, no quill, no ink pot with a nib.**
- **Food:** jowar and ragi flatbreads, rice, toor dal, sesame and coconut oil, curd, ghee, jaggery (never crystal sugar), black pepper, ginger, tamarind, mango, jackfruit.
- **Money and measures:** gold gadyana, silver dramma, copper small change; village dealing in grain measures (kolaga, khandi) and cloth; measures vary by town; credit is witnessed word and a notched stick.
- **Seasons drive plot:** hot dry Feb–May (tanks fall, wells fail); monsoon Jun–Sep (rivers up, carts bog, rock-cutting halts); cool harvest Oct–Jan (cotton and jowar in, caravans move, contracts fall due).
- **Speech:** Appa, Ayya (elder man), Avva, Amma (elder woman), Odeya (lord), Acharya/Swami (teacher), Acari (master craftsman), Mestri (work-gang overseer), Amatya (minister), Nrupa (king). Greetings are rank- and occasion-specific.

## Forbidden (the gate fails the story on any of these)
- **Anachronisms:** paper, quill, chili/chilli, potato, tomato, tea, coffee, crystal sugar, gunpowder, musket, cannon, printing press, photograph, railway, stirrup, horseshoe, spectacles, telescope, magnifying glass, clockwork, minutes/seconds, degrees celsius/fahrenheit, chess, cement, glass windows, gopuram, Nataraja, **vault / vaulted / dome / archway**.
- **Address:** Sir, Mr, Mrs, "-ji", "namaste".
- **Banned AI phrases** (any occurrence fails): tapestry, delve into, embark on a journey, in the heart of, at the heart of, nestled among, nestled in, bustling, vibrant, testament to, a testament, beacon of, resilience, luminous, realm, poignant, symphony of, cascade of, moreover, furthermore, additionally, undoubtedly, undeniably, whimsical, metropolis, remember that, keep in mind.
- **Banned closers and metaphors** — these have been used to death in earlier packs: "smelled of patience", "cracked with a sigh", "cracked, not with a crash", "hardened into something (usable)", "the weight of the record", "the silence changed", "the air changed", "the truth would be hard/cold", "etched in stone/copper/metal", "the water would take", "the river did not care", "a quiet sigh", "a quiet breath", "merely a title", "the record that kept/gave", "he/she walked beside them", "not just copying (words)", "not just a copier", "not just an apprentice".

## Self-check before you report done
Save the file, then run exactly this from the repo root (substitute your filename):

```bash
backend/.venv/bin/python - <<'PY'
import json, re, sys
from pathlib import Path
p = Path("data/agent_stories/rashtrakuta/<YOUR_FILE>.json")
d = json.loads(p.read_text())
pages = d["pages"]
ok = True
if not (6 <= len(pages) <= 10):
    print("FAIL pages", len(pages)); ok = False
for i, pg in enumerate(pages, 1):
    wc = len(re.findall(r"\b[\w']+\b", pg["content"]))
    if pg["number"] != i:
        print("FAIL page number", i); ok = False
    if not (620 <= wc <= 820):
        print(f"FAIL page {i} words={wc}"); ok = False
    if wc != pg.get("word_count"):
        pg["word_count"] = wc
        print(f"fixed word_count page {i} -> {wc}")
    if any(k.startswith("image") for k in pg):
        print("FAIL image field on page", i); ok = False
p.write_text(json.dumps(d, indent=2, ensure_ascii=False))
print("PAGES", [pg["word_count"] for pg in pages])
print("OK" if ok else "NOT OK")
PY
```

If a page is short, **rewrite the page longer with more scene** — do not append filler sentences. If it is long, cut narration, not dialogue or plot. Report back only: filename, page count, per-page word counts, and anything in the INDEX entry you could not deliver.
