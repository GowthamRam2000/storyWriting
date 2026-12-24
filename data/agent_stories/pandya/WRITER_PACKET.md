# Writer packet — Pandya batch (Tamil south India, Madurai and the pearl coast)

You expand an **approved INDEX entry** from `INDEX.yaml` into story JSON. You do not invent a new premise, rename characters, or change the ending.

## Absolute rules
- Images: omit ALL `image_*` fields on every page.
- Output one valid JSON file per story at the path in your handoff. No markdown fences inside the file.
- **INDEX fidelity:** use the INDEX `protagonist` and `supporting_names` exactly. Deliver `dialogue_friction`, `ending_signature`, and `lasting_cost`. Honor `opening_mode`, `story_shape`, `climax_mode`, `resolution_mode`, `ending_register`.
- Never paste INDEX labels into prose (`conflict_engine`, `beat:`, `moral_shape`, etc.).
- Do not read other empires' story folders or `scripts/gate_agent_stories.py`. Do not publish. Do not use any advisor tool.
- **Save the file before you verify it.** Write the JSON to disk first, then run the self-check and fix in place.

## Why this pack is being rebuilt — the thing you must not do
Four readers read all twenty stories of this pack in full. Seven in ten ran the same engine:

> a rigid official threatens the family's livelihood → a child solves a craft problem by physical demonstration → the official relents and hands over a token → **nothing is lost**

One reader's verdict: *"the test succeeds exactly as she predicted; the tension is entirely in whether the adult will accept a result that was never actually in doubt."* Six stories were retired for it. Yours replaces one of them.

**Your story may not contain:**
- an official, inspector, steward, broker or overseer who threatens a family's contract, licence, workshop or land
- a technical or craft demonstration that proves the protagonist right
- an authority figure who is won over and then gives a reward, token, coin, title, promotion or tool

If your story could be summarised as *"she proved it and they believed her"*, it is the wrong story. Your INDEX entry names a different engine. Deliver that one.

## Your three assigned axes
Your INDEX entry carries `conflict_engine`, `protagonist_role` and `moral_shape`, each unique across the pack.

- **`conflict_engine`** — what generates the trouble. If yours says the antagonist is the sea and a frightened horse, then no person in your story may be a villain. If yours says there is no villain anywhere, do not invent one.
- **`protagonist_role`** — who your character is. Several of these protagonists have **no craft at all** — a beach-hand, a hired boy, a grandson. They do not demonstrate expertise and nobody validates them.
- **`moral_shape`** — how the story sits morally. **Not every story is a test of virtue.** One protagonist is confidently wrong and pays. One takes what serves her and is not punished. One faces no moral test at all. Deliver the shape you were given even when a more flattering ending would be easier to write — that instinct is what produced the pack we just retired.

## THE ENDING TEST — read this twice
**The last sentence is the verdict.** Whatever it shows is what the reader believes happened, regardless of what the preceding pages established.

During the repair of this pack, three separate writers added a genuinely good permanent cost — and then cancelled it in the final two sentences:

- pearls glowing in lantern light
- *"both tools warm against her ribs, one borrowed, one given"*
- sunlight on plaster *"caught and held"*

All three honestly believed they had delivered the cost. Every one of them handed the reader a consolation instead.

**Your final page may not:**
- describe any object as *warm*, *smooth*, *worn*, or *still warm*
- put an object in anyone's hand, palm or fingers at the close
- close on an image of the finished work, the saved thing, or light on anything
- give the protagonist a gift, token, coin or tool
- have any character explain the loss, name the lesson, or reassure the protagonist

**End instead on:** a number or list read aloud, a decision spoken, a refusal, someone leaving or being left, an ordinary coldness from a person who will not explain it, or a routine closing over a gap.

The reader should finish slightly uncomfortable. That discomfort is the point.

## Audience: age 14
- Real costs that stay: debts, injuries that don't heal, work lost, a friendship that does not survive. No tidy consolation.
- Adults can be right and unkind, or kind and wrong. Ambiguity is wanted.
- Show emotion through action, body and speech. **No moralising sentence anywhere.**
- Every page must move the plot.

## Schema (per story JSON)
```json
{
  "id": "<INDEX id>", "empire_id": "pandya-dynasty",
  "title": "<INDEX title>", "subtitle": "<INDEX subtitle>",
  "summary": "<INDEX summary, 80–260 chars>",
  "genre_tags": ["historical-fiction", "pandya", "teen", "<INDEX unique tag>"],
  "target_age": 14, "qa_score": 0.94,
  "qa_feedback": "Indexed by Claude Opus 5; prose by Claude Sonnet 5; pending review",
  "generation_status": "published", "revision_count": 0,
  "memory": { "protagonist_role": "…", "main_setting": "…", "central_object": "…",
    "conflict_engine": "<INDEX conflict_engine>", "climax_mode": "<INDEX climax_mode>",
    "resolution_mode": "<INDEX resolution_mode>", "ending_register": "<INDEX ending_register>",
    "story_shape": "<INDEX story_shape>" },
  "pages": [ { "number": 1, "content": "…", "word_count": 900 } ]
}
```
- **6–9 pages, each 760–1180 real words.** This pack uses a longer page than other packs — its surviving stories run a median of 930 words. Do not write 650-word pages; they will read as stunted beside their shelf-mates and the gate will fail them.
- Page numbers run 1..N with no gaps. Leave `reviews` out.

## Craft bar
- Open per `opening_mode`, in conflict or motion within three sentences. **Never open on a smell.** Your first sentence must contain a physical action or a line of speech. Never open with *once upon a time, long ago, in the ancient, in a land*.
- Dialogue friction on the page, in speech, by page 3. **Every page needs speech.**
- Middle pages escalate; never re-teach an earlier page's lesson.
- Name emotions rarely; enact them. **No soft-AI emotion compounds** — quiet pride, tired pride, focused calm, fierce relief, trembling courage, and anything of that shape.
- **At most 15% of sentences may run 45 words or longer.** Count before reporting.
- No paragraph appears twice. No sentence is shared with another story in this pack.

## Period texture
- **Place:** Madurai and its weaving quarters, the pearl coast at Korkai and the Gulf of Mannar, the cart roads inland, the hill country east of the plains.
- **Records:** palm leaf ruled and incised with an iron stylus, lampblack rubbed in. **No paper, no quill.**
- **Money:** gold and copper coin; village dealing in grain measures and cloth; wages often reckoned by the piece or the head, not the day.
- **Food:** rice, millet, tamarind, pepper, ginger, buttermilk, curd, ghee, jaggery, coconut, banana leaf, betel. **No chili, potato, tomato, tea, coffee.**
- **Seasons:** hot dry months when tanks fall and pearl banks and salt pans work hardest; the northeast monsoon Oct–Dec when the coast closes; the harvest and sailing season after.
- **Speech:** Appa, Amma, Anna, Akka, Ayya. Rank- and occasion-specific. **Never "-ji", "Sir", "Mr", "Mrs", "namaste".**

## Forbidden (the gate fails the story on any of these)
- **Anachronisms:** paper, quill, chili/chilli, potato, tomato, tea, coffee, gunpowder, musket, cannon, printing press, photograph, railway, spectacles, **gopuram** (Madurai's great gateways are Nayak-period, centuries later), **Nataraja**, **vault / vaulted / dome / archway**.
- Do not write "the colour of weak tea" or any tea simile — it appeared five times across this catalogue and has been removed.
- **Address:** Sir, Mr, Mrs, "-ji", "namaste".
- **Banned AI phrases:** tapestry, delve into, embark on a journey, in the heart of, at the heart of, nestled among, nestled in, bustling, vibrant, testament to, a testament, beacon of, resilience, luminous, realm, poignant, symphony of, cascade of, moreover, furthermore, additionally, undoubtedly, undeniably, whimsical, metropolis, remember that, keep in mind.

## Self-check before you report done
```bash
backend/.venv/bin/python - <<'PY'
import json, re
from pathlib import Path
p = Path("data/agent_stories/pandya/<YOUR_FILE>.json")
d = json.loads(p.read_text()); pages = d["pages"]; ok = True
if not (6 <= len(pages) <= 9):
    print("FAIL pages", len(pages)); ok = False
for i, pg in enumerate(pages, 1):
    wc = len(re.findall(r"\b[\w']+\b", pg["content"]))
    if pg["number"] != i: print("FAIL page number", i); ok = False
    if not (760 <= wc <= 1180): print(f"FAIL page {i} words={wc}"); ok = False
    if wc != pg.get("word_count"): pg["word_count"] = wc
    if '"' not in pg["content"]: print(f"FAIL page {i} has no speech"); ok = False
    if any(k.startswith("image") for k in pg): print("FAIL image field", i); ok = False
t = " ".join(pg["content"] for pg in pages)
s = re.split(r"(?<=[.!?])\s+", t); long = [x for x in s if len(x.split()) >= 45]
print(f"long sentences {len(long)}/{len(s)} = {100*len(long)//len(s)}% (must be <=15)")
tail = pages[-1]["content"][-600:]
for bad in ["warm", "smooth", "worn", "gift", "hand", "palm", "fingers"]:
    if re.search(r"\b%s\b" % bad, tail, re.I):
        print(f"WARN '{bad}' in final 600 chars — check the ENDING TEST and rewrite")
p.write_text(json.dumps(d, indent=2, ensure_ascii=False))
print("PAGES", [pg["word_count"] for pg in pages]); print("OK" if ok else "NOT OK")
PY
```

If a page is short, **rewrite it longer with more scene** — never append filler. Report back: filename, page count, per-page word counts, long-sentence percentage, your first sentence verbatim, your final two sentences verbatim, and anything in the INDEX you could not deliver.
