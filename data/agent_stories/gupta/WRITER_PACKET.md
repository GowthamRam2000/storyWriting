# Writer packet — Gupta batch (Claude Opus prose, Fable index)

You expand an **approved INDEX entry** from `INDEX.yaml` into story JSON. You do not invent a new premise, rename characters, or change the ending.

## Absolute rules
- Images: omit ALL `image_*` fields on every page.
- Output one valid JSON file per story at the path given in your handoff. No markdown fences inside the file.
- **INDEX fidelity:** use INDEX `protagonist` and `supporting_names` exactly; deliver `dialogue_friction`, `ending_signature`, and `lasting_cost`. Honor `opening_mode`, `story_shape`, `climax_mode`, `resolution_mode`, `ending_register`.
- Never paste INDEX labels into prose (`hook_out`, `beat:`, `opening_mode`, etc.).
- Do not read other empires' story folders, `backend/app/pipeline/story_quality.py`, or any files beyond the three named in your handoff. Do not publish to Firestore. Do not use any advisor tool.

## Content policy (STRICT — this batch is secular)
- **No religion on the page**: no temples, shrines, monks, priests, rituals, prayers, chanting, gods, festivals framed religiously, no "Bhagavan". Oil lamps for light are fine; a harvest meal is fine.
- **No real historical figures** as characters or by name — no rulers, no astronomer/poet celebrities. Era texture only ("the court's new star tables", "the king's road"), always unnamed.
- **No war politics, no caste/varna, no communal framing.** Conflicts are craft, weather, trade, family, animals, water, error, injury.

## Audience: age 14 (teen 12–16)
- Real costs that stay: debts, injuries that don't fully heal, orders lost, seasons that fail. No tidy consolation.
- Ambiguity is allowed: adults can be right and unkind, or kind and wrong. Rivals stay rivals who cooperate, not friends.
- Show emotion through action, body, and speech. No moralizing sentence anywhere; the reader assembles the lesson.
- Sentences may run longer than a younger book's, but every page must move the plot.

## Schema (per story JSON)
```json
{
  "id": "<INDEX id>", "empire_id": "gupta-empire",
  "title": "<INDEX title>", "subtitle": "<INDEX subtitle>",
  "summary": "<INDEX summary, 80–220 chars>",
  "genre_tags": ["historical-fiction", "gupta", "teen", "<INDEX unique tag>"],
  "target_age": 14, "qa_score": 0.93,
  "qa_feedback": "Indexed by Claude Fable 5; prose by Claude Opus; pending review",
  "generation_status": "published", "revision_count": 0,
  "memory": { "protagonist_role": "…", "main_setting": "…", "central_object": "…",
    "conflict_engine": "<INDEX conflict_engine>", "climax_mode": "<INDEX climax_mode>",
    "resolution_mode": "<INDEX resolution_mode>", "ending_register": "<INDEX ending_register>",
    "story_shape": "<INDEX story_shape>" },
  "pages": [ { "number": 1, "content": "…", "word_count": 700 } ]
}
```
- **6–10 pages**, each **620–820 real words** (count them; set `word_count` accurately). Choose the page count that serves the INDEX `story_shape` — a single-night story may earn 6, a season arc or journey may earn 8–10. Never pad to reach a count; never compress the climax to fit one.
- `reviews` will be added later by other agents; leave it out.

## Craft bar (Vijayanagara-grade)
- Open per `opening_mode` and be in conflict or motion within 3 sentences. Never open on a smell unless INDEX says so.
- Dialogue friction: someone refuses, disputes, or withholds — on the page, in speech, by page 3.
- Middle pages escalate; never re-teach an earlier page's lesson. The final page lands `ending_signature` + visible `lasting_cost`.
- Period texture from THIS story's `period_anchors` and the fact sheet: dinara coins, palm-leaf/birch-bark + reed pen and lampblack ink, patola silk, wheat rotis/ghee/curd/jaggery, black and long pepper, monsoon and winter fog, Ganges boats. Speech: pita, mata, bhrata, Arya/Devi, Namaskara.
- **Anachronisms forbidden**: paper, quill, chili, potato, tomato, tea, coffee, sugar-as-crystal (use jaggery/guda), gunpowder, musket, railway, photograph, printing press, gopuram, Nataraja, Sir/Mr/Mrs, -ji honorifics, stirrups, chess.
- **Banned AI phrases**: tapestry, delve, embark, in the heart of, nestled, bustling, vibrant, testament to, beacon of, resilience, luminous, realm, poignant, symphony of, moreover, furthermore, once upon a time, long ago, whimsical — and all soft-AI emotion compounds (focused calm, quiet pride, trembling courage, taut bravery, fierce relief, settled pride, etc.). Name emotions rarely; enact them instead.
- No paragraph appears twice. No sentence shared with another story. Narration one-liners belong inside paragraphs; a single-sentence paragraph is reserved for true dramatic beats (max ~2 per page).

## Self-check before you stop (mandatory, run it)
```bash
backend/.venv/bin/python - <<'EOF'
import json, re, sys
for p in [PATHS]:
    d = json.load(open(p))
    full = "\n".join(pg["content"] for pg in d["pages"])
    for pg in d["pages"]:
        wc = len(re.findall(r"\b[\w']+\b", pg["content"]))
        status = "OK" if 620 <= wc <= 820 else "FAIL"
        print(p, "page", pg["number"], wc, status, "(stored:", pg.get("word_count"), ")")
    for pat in [r"\bpaper\b", r"\bquill\b", r"\bchili\b", r"\btea\b", r"\bcoffee\b", r"\bpotato\b", r"\btomato\b",
                r"\btemple\b", r"\bshrine\b", r"\bmonk\b", r"\bpriest\b", r"\bprayer\b", r"\bpray\b", r"\bgod\b", r"\bgods\b",
                r"\bSir\b", r"\bMr\b", r"\bMrs\b", r"-ji\b", r"\btapestry\b", r"\bnestled\b", r"\bbustling\b", r"\bvibrant\b"]:
        hits = re.findall(pat, full, flags=0 if pat in (r"\bSir\b", r"\bMr\b", r"\bMrs\b") else re.IGNORECASE)
        if hits: print(p, "FORBIDDEN", pat, len(hits))
EOF
```
Replace `[PATHS]` with your file paths. Fix every FAIL/FORBIDDEN by rewriting prose (never by padding with repeats), re-run until clean, and paste the final clean output in your report.
