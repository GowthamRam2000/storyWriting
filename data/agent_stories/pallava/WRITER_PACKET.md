# Writer packet (Composer 2.5 — L3 / L2)

Synced from `.cursor/skills/agent-story-author/templates/WRITER_PACKET.md`.

You expand an **approved INDEX entry** into story JSON (L3), or apply a narrow repair (L2). You do not invent a new premise.

**Source of truth for this batch:** [`INDEX.yaml`](INDEX.yaml)  
**Craft law:** [`.cursor/skills/agent-story-author/quality-bar.md`](../../../.cursor/skills/agent-story-author/quality-bar.md)  
**Active fixes:** [`.cursor/skills/agent-story-author/repair-plan.md`](../../../.cursor/skills/agent-story-author/repair-plan.md)

## Absolute rules
- Model: **Composer 2.5 only**. Never fast mode. Do NOT call Gemini, Ollama, Kimi, OpenRouter, or Vertex.
- Images: omit all `image_*` fields.
- Follow INDEX page beats in order (L3). **Never paste INDEX labels into prose** (`hook_out`, `Hook of morning`, `beat:`, `Forest unfinished teacher`, etc.).
- **INDEX fidelity:** use INDEX `protagonist` and `supporting_names` exactly; deliver `dialogue_friction`, `ending_signature`, and `lasting_cost`.
- Output one JSON file at the path given in the handoff.
- Valid JSON only (no markdown fences in the file).

## Schema
See skill `templates/story.schema.md`. Required:
- `empire_id`, `id`, `title`, `subtitle`, `summary`, `genre_tags`, `target_age: 12`
- `qa_score: 0.93`, `generation_status: "published"`
- `qa_feedback: "Indexed by Grok 4.5; prose by Composer 2.5"`
- Exactly 6 pages; each `word_count` accurate; **620–820 words** per page of **new** prose

## Craft (Maratha bar)
- Open in conflict/action within 3 sentences
- Include INDEX `dialogue_friction` — someone refuses; prefer adult–adult argument, not only mentor→child agreement
- End with INDEX `ending_signature` + visible `lasting_cost` (not souvenir + nod + “continues”)
- Sensory detail from THIS job’s materials — not generic gulls/monsoon/`bay black and breathing`
- Show emotion via action/body/speech — **never** soft-AI compounds (`trembling courage`, `nervous bravery`, `gentle courage`, `focused calm`, …)
- Show period in objects/actions; never write “later centuries/kings” lectures or “gods if you believe” winks
- Pages 3–5 must advance plot; do not re-teach the same lesson

## Forbidden (grep before stop)
### Meta / padding / outline
- `Hook of`, `Beat:`, `PAGE GOAL`, outline labels, `unfinished teacher` as spoken lesson title
- Any paragraph repeated twice; any long line thrice

### Anachronisms (Pallava examples)
chili/chilli, paper, gopuram, gunpowder, musket, railway, photograph, printing press, Sir/Mr/Mrs, -ji honorifics

### Soft AI / formula / stock
tapestry, delve into, embark on a journey, in the heart of, nestled, bustling, vibrant, testament to, beacon of, resilience, luminous, realm, poignant, symphony of, moreover, furthermore, additionally, in conclusion, it's important to note, remember that, once upon a time, long ago, whimsical  
focused calm, soft pride, taut bravery, fierce relief, trembling courage, nervous bravery, gentle courage, quiet courage, clear-eyed pride, tired pride, settled pride  
pepper ghost, pepper gods, lesson not trophy, wake true weight true, bay black and breathing (avoid unless uniquely INDEX-mandated **once**)

## Self-check before stop (mandatory)
1. Word counts 620–820; fix by writing new beats, **not** by pasting old paragraphs.
2. Scan for duplicate paragraphs (split on blank lines); rewrite dups.
3. Grep forbidden/meta/soft-AI/stock terms; rewrite hits.
4. Confirm names match INDEX; ending matches `ending_signature` and shows `lasting_cost`.
5. Confirm middle conflict matches INDEX (e.g. neighbor refusal still present if INDEX requires it).
6. JSON parses. Do not publish to Firestore.
