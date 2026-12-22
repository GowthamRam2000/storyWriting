# Writer Packet — Kakatiya Dynasty (1163–1323 CE, 20 stories)

You expand **one approved INDEX entry** from `INDEX.yaml` into one story JSON file. You do not invent a new premise, rename characters, soften `lasting_cost`, or swap `ending_signature`.

The reader is about thirteen. The two words the commissioning reader used were **amazing** and **readable**. Both are tests. A story that passes every rule below and is a slog to read has failed.

## Readability law (this pack's first rule)

1. **One craft term per sentence, and it earns its place.** A Telugu or trade word appears once with its meaning plain from the action (`the tumu, the stone sluice at the foot of the bund`), then is simply used. Never stack three technical nouns in a sentence. If a thirteen-year-old would have to re-read a sentence, rewrite it.
2. **Paragraphs, not one-liners.** Narration runs in paragraphs of two to five sentences. A dialogue turn is its own paragraph. At most one stand-alone one-sentence narration beat per page.
3. **Sentences under 45 words.** Most between 8 and 25. Vary them.
4. **People talk like people.** Dry humour, teasing between siblings, an aunt who complains, a child who gets the giggles at the wrong moment. Every page has speech. Every story has at least two moments that would make a reader smile, even the sad ones.
5. **The reader always knows three things:** where we are, what the protagonist wants right now, and what goes wrong if they do not get it. Re-anchor at the top of each page in a clause, not a recap.
6. **Start in motion.** Sentence one is an action or a line of speech. Never weather, never a smell, never a description of the town.
7. **Want, then obstacle, then choice.** Each page ends with the situation changed. Pages 3–5 must not teach the same lesson twice.

## Craft law

- **No vindication engine.** None of these stories is: an official or broker threatens the family, the child proves something by a public test, the adult is humiliated, a reward is handed over. If your draft can be summarised as *"they proved it and the adults believed them"*, go back to the INDEX.
- **The protagonist is allowed to be wrong**, and in several stories is. Follow the INDEX on who is wrong about what.
- **A real refusal before the climax.** An adult, or a friend, says no and means it. Prefer adult-to-adult arguments about money, duty, pride or delay that leave something behind.
- **Nobody states the moral.** No one explains what the story means.
- **Cost and tone are separate.** Every story keeps its `lasting_cost` visible at the end. That does not make every story grim. Honour the INDEX `tone` field: some of these are funny, some are adventures, some are tender. A comic story still ends with something lost; a sad one still has lightness in it.

## The Ending Test (read twice)

**The final two sentences are the verdict.** Whatever they show is what the reader believes happened.

- Do not describe any object on the final page as *warm*, *smooth*, *worn* or *still warm*.
- Do not close with a tool, stone, thread, coin or leaf held in a palm or pocketed as a keepsake.
- Do not close on light catching water, stone, metal or finished work.
- Do not end with an elder's nod, a reassuring speech, or "tomorrow the work would begin again".
- The final page is **at least half in scene** (people doing and saying things), not a narrated epilogue.
- End on the INDEX `ending_signature`, which is always concrete: a count read out, a gap in a row, a job given to someone else, a greeting not returned, a door that now stays shut, a joke that falls flat.

## Kakatiya period rules

Read `scripts/empire_fact_sheets/kakatiya-dynasty.yaml` (including `verified_facts`, `anachronism_traps` and the name lists) before writing.

- **Place and time:** the country around Orugallu and the coast at Motupalli (characters never say "Telangana"). The capital is **Orugallu** (never "Warangal city" in dialogue; never Hyderabad or Golconda). Real rulers stay off-stage: the ruler is "the maharaja" or "the palace", felt through orders, tolls, labour days and deadlines. No battle scenes. No conflict built on religion or caste. Temples are workplaces and landmarks, not the subject of disputes.
- **Records:** palm leaf and an iron stylus, lampblack rubbed in to show the letters; stone inscriptions for grants. **Never paper, never a quill or pen, never ink on a page.**
- **No:** chili, potato, tomato, maize, tobacco, groundnut, cashew, guava, papaya, tea, coffee, guns, gunpowder, glass windows, glass mirrors, clocks, minutes, rupees, zamindars, buttons, trousers, forks.
- **Money and time:** coins are the gold `gadyana` and `mada` and the silver `ruka`; never state how many of one make another. Time is by the `ghati` (a sinking-bowl measure, a little under half an hour), the `jamu` (a watch), sunrise and sunset.
- **Uncertain history stays vague:** do not recite duty rates, tank-building dates, or recipes for the light bricks. A fact marked LOW in the fact sheet is never stated as fact by the narrator.
- **Yes:** rice under tanks, jowar and millets on dry land, black gram, sesame, tamarind, jaggery, black pepper and dried ginger for heat, buttermilk, mango and jackfruit in the hot season.
- **Speech:** `ayya` / `amma` to elders and strangers (never the modern `-garu`); `anna`, `akka`, `tammudu`, `chelli` for siblings and near-siblings; `ayyo` for shock. Never *namaste*, *Sir*, *Mr*, *Mrs*, *Captain*. Use these lightly: a few per page, not every line.
- **Names:** use exactly the INDEX `protagonist` and `supporting_names`. Do not invent further named people; refer to extras by role (*the toll clerk*, *the bullock driver's wife*).

## Hard bans (grep before reporting done)

- **Outline leaks:** never print INDEX labels (`beat`, `hook_out`, `must_include`, `conflict_engine`, "Act", "Climax") in prose.
- **Soft-AI virtue compounds (FAIL on first hit):** `(nervous|gentle|trembling|taut|fierce|soft|quiet|tired|clear-eyed|settled|focused)` + `(courage|bravery|pride|calm|relief|joy)`.
- **AI clichés:** tapestry, delve, embark on a journey, in the heart of, nestled, bustling, vibrant, testament to, beacon of, resilience, luminous, realm, poignant, symphony of, cascade of, moreover, furthermore, additionally, undoubtedly, whimsical, metropolis, "it wasn't just", "for the first time", "its own kind of", "not the same as", "something like", "a breath she/he didn't know".
- **Dialogue-tag tics:** never `said, her voice low/flat/level/tight`. Use plain `said`, or an action beat.
- **Emotion summaries:** no similes for understanding or feeling ("comprehension crossed his face like..."). Show it in what hands and feet do.
- **Pipeline regex traps:** never `<number> degrees`, `chemical reaction`, `acid`, `etching`, `magnifying glass`, `telescope`, `microscope`, `clockwork`.
- No duplicated paragraph (80+ characters) inside a story. No sentence of 12+ words shared with another story.

## Length and JSON

**7 pages** (6 or 8 only if the INDEX entry says so), each **640–800 words** (hard gate 620–820). Count with `len(re.findall(r"\b[\w']+\b", content))` and store the exact `word_count` on every page. Separate paragraphs with a blank line (`\n\n`). No image fields anywhere.

```json
{
  "id": "<INDEX id>",
  "empire_id": "kakatiya-dynasty",
  "title": "<INDEX title>",
  "subtitle": "<INDEX subtitle>",
  "summary": "<INDEX summary, 90–220 chars>",
  "genre_tags": ["historical-fiction", "kakatiya", "young-readers", "<INDEX unique tag>"],
  "target_age": 13,
  "qa_score": 0.95,
  "qa_feedback": "Drafted from INDEX; awaiting literary review.",
  "generation_status": "completed",
  "revision_count": 0,
  "memory": {
    "protagonist_role": "<INDEX>",
    "main_setting": "<INDEX setting>",
    "central_object": "<INDEX>",
    "conflict_engine": "<INDEX>",
    "climax_mode": "<INDEX>",
    "resolution_mode": "<INDEX>",
    "ending_register": "<INDEX>",
    "story_shape": "<INDEX>"
  },
  "pages": [{ "number": 1, "content": "...", "word_count": 720 }]
}
```

## Your contract is in two files

- `INDEX.yaml`: your story's entry (title, subtitle, names, setting, tone, premise, who_is_wrong, lasting_cost, ending_signature, genre_tags). Write the JSON `summary` yourself from the premise: 90–220 characters, no spoilers.
- `INDEX_PAGES.yaml`: the same story by number (memory values for the JSON, the two `smiles`, the `friction`, and one beat per page). One beat is one page. Expand each in scene.

The voice to match is the approved pilot, `PILOT_01_the_third_plank.md`. Read its first two pages and its last page once, for sentence length, paragraphing and how humour sits beside trouble. Do not borrow its images, its jokes, its similes or its sentence shapes; your story has its own. In particular avoid the pilot's habits: "pointed with his chin", "like a door that wanted oil", "Nobody told her to. Nobody told her not to", and paired "It was not X. It was Y." sentences.

Similes: at most two per page, and each from the world of your story's own trade.

## Amendments after wave 1 (shared habits to avoid)

The first stories were good and shared a few habits. Twenty stories must not sound like one writer's tics:
- "for a long time" / "a long time" / "looked at it for a long time": at most once per story.
- "did not shout", "Nobody laughed", "Nobody said anything", "said nothing at all": at most one of these per story. Find another way to show a silence.
- "That was all." as its own sentence: at most once per story.
- Trees and woods are local: neem, tamarind, teak, babul, palmyra, mango, banyan. No ash, oak, pine or elm.
- Kin terms beyond the packet's list are fine if common Telugu (Nanamma, Tata, Atta, Mama) and used lightly.

## Working rules for writer agents

- Save the file first, then verify, then fix in place. Do not hold a draft in your reply.
- Read only: this packet, the fact sheet, your entries in `INDEX.yaml` and `INDEX_PAGES.yaml`, and the three pilot pages named above. Do not read other story files or the detector source.
- Do not call any advisor tool and do not spawn agents.
- Your first draft will come in short. Expect it; expand scenes (more exchange, more doing), never recap or repeat to reach the band.

## Mandatory self-check

Run from the repo root after saving, and fix until it prints `SELF-CHECK PASS`:

```bash
backend/.venv/bin/python scripts/kakatiya_self_check.py data/agent_stories/kakatiya/<YOUR_FILE>.json
```

Then re-read your own last page once against the Ending Test, and your first page once against the Readability law, before you report. Report in five lines: file, page word counts, the lasting cost as it appears on the last page (quote the final two sentences), and anything in the INDEX entry you could not honour.
