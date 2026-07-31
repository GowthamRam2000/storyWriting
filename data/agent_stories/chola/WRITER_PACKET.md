# Writer packet — Chola batch (Tamil south India, 850–1279 CE)

You expand an **approved INDEX entry** from `INDEX.yaml` into story JSON. You do not invent a new premise, rename characters, or change the ending.

## Absolute rules
- Images: omit ALL `image_*` fields on every page.
- Output one valid JSON file per story at the path given in your handoff. No markdown fences inside the file.
- **INDEX fidelity:** use INDEX `protagonist` and `supporting_names` exactly. Deliver `dialogue_friction`, `ending_signature`, and `lasting_cost`. Honor `opening_mode`, `story_shape`, `climax_mode`, `resolution_mode`, `ending_register`.
- Never paste INDEX labels into prose (`conflict_engine`, `beat:`, `opening_mode`, `story_shape`, etc.).
- Do not read other empires' story folders, `backend/app/pipeline/story_quality.py`, `scripts/gate_agent_stories.py`, or any file beyond the three named in your handoff. Do not publish to Firestore. Do not use any advisor tool.
- **Save the file before you verify it.** Write the JSON to disk first, then run the self-check below and fix in place.

## Content policy (STRICT — temples are economy, never devotion)
The Chola country is full of temples and you may not pretend otherwise. They appear as **the region's largest landholder, employer, creditor, grain store, and customer** — never as places of worship.

- **Write the money and the labour.** A temple pays wages, keeps accounts, buys cloth and bronze and lime, lends paddy against a harvest, inspects delivered work, and disputes the bill. All of that is fair game and is where your conflict lives.
- **Never on the page:** prayer, ritual, puja, chanting, deities by name or description, priests, offerings, pilgrimage, devotion, processions framed religiously, or the words *sacred, holy, blessed, shrine, sanctum, altar*. Never say what a carved or cast figure depicts — a bronze is "the casting", "the commissioned piece", "the figure".
- A festival appears only as a **market day or a delivery deadline**. A conch is a signal instrument. A bell marks a shift.
- **No real historical figures**, ever — no Chola kings or their families, no saints, no poets. Era texture only ("the court", "the royal order", "the assembly's writ", "the guild's ledger"), always unnamed as a person.
- **No war politics, no caste or varna language, no communal framing.** Conflicts are craft, weather, water, trade, measurement, money, family, error, and injury.

## Audience: age 14 (teen 12–16)
- Real costs that stay: debts, injuries that don't fully heal, orders lost, seasons that fail, credit taken by someone else. No tidy consolation.
- Ambiguity is allowed and wanted: adults can be right and unkind, or kind and wrong. Rivals stay rivals who cooperate; they do not become friends.
- Show emotion through action, body, and speech. **No moralizing sentence anywhere** — the reader assembles the lesson.
- Sentences may run longer than a younger book's, but every page must move the plot.

## Schema (per story JSON)
```json
{
  "id": "<INDEX id>", "empire_id": "chola-empire",
  "title": "<INDEX title>", "subtitle": "<INDEX subtitle>",
  "summary": "<INDEX summary, 80–220 chars>",
  "genre_tags": ["historical-fiction", "chola", "teen", "<INDEX unique tag>"],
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
- **6–10 pages**, each **620–820 real words** (count them; set `word_count` accurately). Choose the page count that serves the INDEX `story_shape`. Never pad to reach a count; never compress the climax to fit one.
- Page numbers run 1..N with no gaps. `reviews` will be added later by other agents; leave it out.

## Craft bar
- Open per `opening_mode` and be in conflict or motion within 3 sentences. Never open on a smell. Never open with: *once upon a time, long ago, this is a story, our story begins, in the ancient, in a land*.
- Dialogue friction: someone refuses, disputes, or withholds — on the page, in speech, by page 3.
- Middle pages escalate; never re-teach an earlier page's lesson. The final page lands `ending_signature` and a visible `lasting_cost`.
- Name emotions rarely; enact them instead. **No soft-AI emotion compounds** — focused calm, quiet pride, tired pride, settled pride, trembling courage, taut bravery, fierce relief, clear-eyed pride, and anything of that shape.
- No paragraph appears twice. **No sentence is shared with another story in this pack.** Narration one-liners belong inside paragraphs; a single-sentence paragraph is reserved for a true dramatic beat (max ~2 per page).
- **The last page must be at least half in scene.** A specific hour, a specific place, present action, and at least one exchange of speech. Do not close by summarising the following weeks — dramatise one concrete moment and let the consequences show inside it.
- **Sentence length discipline — this is measured, not judged.** No more than **15%** of your sentences may run 45 words or longer. The first writer in this batch turned in 31% and had to rewrite. If a sentence carries three or more clauses strung on "and"/"because", break it into two or three. Every page needs some short sentences. Count before you report:

```bash
backend/.venv/bin/python - <<'PY'
import json, re
d = json.load(open("data/agent_stories/chola/<YOUR_FILE>.json"))
t = " ".join(p["content"] for p in d["pages"])
s = re.split(r"(?<=[.!?])\s+", t)
long = [x for x in s if len(x.split()) >= 45]
print(f"long={len(long)} of {len(s)} = {100*len(long)//len(s)}%  (must be <=15%)")
PY
```

- **The first sentence may not name a smell.** "Never open on a smell" is an absolute rule and the most-broken one in this batch. Your opening sentence must contain a physical action or a line of speech. Do not satisfy this by moving the smell to sentence two — keep it out of the first paragraph.
- **Dialogue density:** every page needs speech on it. A page with no one talking is a page of summary.

### Your story's spine is assigned, and it is not the same as anyone else's
Your INDEX entry names three axes that are unique to your story across the whole pack:

- **`conflict_engine`** — what actually generates the trouble. If yours says the antagonist is the sea, then no person in your story may be dishonest. If yours says there is no villain, do not invent one.
- **`protagonist_role`** — who your character is. Only one story in this pack has a record-keeper in it. If your role is "rope-hand" or "carter" or "deckhand", your character does not keep a tally, does not read out a number, and does not catch anyone falsifying anything.
- **`moral_shape`** — how the story sits morally. **Not every story is a test of honesty.** One ends with the protagonist partly at fault and never told. One ends with her choosing her own interest and not being punished. One has no moral test at all. Deliver the shape you were given, even when a truth-telling beat would feel more satisfying to write — that instinct is exactly what made the first version of this pack six copies of one story.

Do not drift toward "young person discovers a discrepancy and says the true number out loud." That was the previous version of this pack, in all six stories, and it is why they are being rewritten.

### BANNED ENDING — read this twice
The 25 stories previously written for this empire almost all ended the same way: **the protagonist closes their hand around a tool, notices it is warm or smooth or worn, and is thereby confirmed as a craftsperson.** Twenty-one of twenty-five ended with a hand.

You may not end that way. Specifically, your final paragraph must NOT contain:
- a hand, fingers, thumb, palm, or grip closing on / tracing / resting on an object
- an object described as *warm*, *still warm*, *smooth*, *worn*, or *heavy in her hands*
- the protagonist picking up the next piece of work as a closing image
- any variant of "she knew what it could do now, and what it cost"

End instead on: a decision spoken aloud, a refusal, someone leaving, a bargain struck on unequal terms, a number read out, a thing given away, a door or gate or gate-sluice closing on someone else's say-so. Land the INDEX `ending_signature`, in scene, with speech.

## Period texture (from the fact sheet — use THIS story's `period_anchors` first)
- **Place:** Kaveri delta and its tanks and anicuts, Thanjavur and Gangaikonda Cholapuram, the ports at Nagapattinam and Korkai, the Gulf of Mannar pearl banks, the sea road east to Srivijaya.
- **Bronze:** lost wax, so the model is destroyed to make the piece and a bad pour cannot be re-run; alloy weighed before melting and uncorrectable after.
- **Records:** palm leaf boiled, dried, ruled, incised with an iron stylus (*ekkol*), lampblack rubbed in. Copper-plate charters punched into sheet metal — a wrong letter scraps the plate. **No paper, no quill, no nib.**
- **Ships:** plank-built, edge-joined, caulked with coir and pitch; a sprung seam is found by the water it lets in. Corbelled stone ashore — **no arch, no vault, no dome**.
- **Water and land:** tanks, anicuts, sluice gates opened by written village order and closed by argument; land measured in rods and *kuli*, every survey contested because the Kaveri moves its banks.
- **Assembly:** village *sabha* committees seated by *kudavolai* — names on palm-leaf tickets, drawn from a pot by a child.
- **Food:** rice, tamarind, pepper, ginger, buttermilk, curd, ghee, jaggery (never crystal sugar), coconut, banana leaf, betel and areca. **No chili, potato, tomato, tea, coffee.**
- **Money:** gold *kasu* and *madai*, silver and copper small change; village dealing in paddy measures (*kalam*, *marakkal*) and cloth; credit is witnessed word, a notched stick, or a guild ledger line.
- **Seasons:** hot dry Feb–May (tanks fall, salt pans and pearl banks work hardest); rains Jun–Dec with the heavy northeast monsoon Oct–Dec (river high, carts bog, sea closed); Jan–Mar harvest and sailing season (contracts fall due, ships leave east on the winter wind).
- **Speech:** Appa, Amma, Anna, Akka, Ayya; Udaiyar (lord); Kanakkan (accountant); Perunthachan (master builder). Rank- and occasion-specific. **Never "-ji", "Sir", "Mr", "Mrs", "namaste".**

## Forbidden (the gate fails the story on any of these)
- **Anachronisms:** paper, quill, chili/chilli, potato, tomato, tea, coffee, crystal sugar, gunpowder, musket, cannon, printing press, photograph, railway, stirrup, horseshoe, spectacles, telescope, magnifying glass, clockwork, minutes/seconds, degrees celsius/fahrenheit, chess, cement, glass windows, gopuram, Nataraja, **vault / vaulted / dome / archway**.
- **Address:** Sir, Mr, Mrs, "-ji", "namaste".
- **Banned AI phrases** (any occurrence fails): tapestry, delve into, embark on a journey, in the heart of, at the heart of, nestled among, nestled in, bustling, vibrant, testament to, a testament, beacon of, resilience, luminous, realm, poignant, symphony of, cascade of, moreover, furthermore, additionally, undoubtedly, undeniably, whimsical, metropolis, remember that, keep in mind.
- **Banned closers and metaphors** — used to death in earlier packs: "smelled of patience", "cracked with a sigh", "cracked, not with a crash", "hardened into something (usable)", "the weight of the record", "the silence changed", "the air changed", "the truth would be hard/cold", "etched in stone/copper/metal", "the water would take", "the river did not care", "a quiet sigh", "a quiet breath", "merely a title", "the record that kept/gave", "he/she walked beside them", "not just copying (words)", "not just an apprentice", "the hands of a dyer's son", "a potter's hand".

## Self-check before you report done
Save the file, then run exactly this from the repo root (substitute your filename):

```bash
backend/.venv/bin/python - <<'PY'
import json, re, sys
from pathlib import Path
p = Path("data/agent_stories/chola/<YOUR_FILE>.json")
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
tail = pages[-1]["content"][-600:]
for bad in ["warm", "smooth", "worn", "grip"]:
    if re.search(r"\b%s\b" % bad, tail, re.I):
        print(f"WARN banned ending word '{bad}' in final 600 chars — rewrite the ending")
p.write_text(json.dumps(d, indent=2, ensure_ascii=False))
print("PAGES", [pg["word_count"] for pg in pages])
print("OK" if ok else "NOT OK")
PY
```

If a page is short, **rewrite the page longer with more scene** — do not append filler sentences. If it is long, cut narration, not dialogue or plot. Report back only: filename, page count, per-page word counts, and anything in the INDEX entry you could not deliver.
