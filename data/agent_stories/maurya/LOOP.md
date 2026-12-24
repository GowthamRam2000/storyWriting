# Maurya 20-story loop goal

**Empire:** `maurya-empire` · **Folder:** `data/agent_stories/maurya/`
**Pipelines:** `.cursor/skills/agent-story-author` → gate → literary QA → elevate (Maratha then Vijayanagara peer)

## Success criteria
1. INDEX locked (20 unique protagonists; sticky lasting_cost; dialogue_friction)
2. 20 JSON stories, 6×620–820, INDEX-faithful
3. `gate_agent_stories.py --empire maurya-empire --expect 20` → **20/20**
4. L4 literary QA vs Maratha samples + Vijaya peers → **0 FAIL / 0 REVISE**
5. Elevate until PEER/NEAR (no BELOW_PEER) via `agent-story-elevate`
6. Publish only when literary PASS

## Wave status
| Step | Status |
|------|--------|
| L4 INDEX | locked; 20 distinct premises, protagonists, costs, and endings |
| L3 prose 01–20 | repaired; duplicate scene tails and rubric-like prose removed |
| L1 gate | **PASS 20/20** on 2026-07-20 |
| Direct literary QA | **PASS**; all 20 endings read, static audit 0 issues |
| Vijayanagara peer comparison | **BELOW_PEER** overall; endings NEAR, middles require elevation |
| L1 publish | pending |

## Repair record — 2026-07-20

- Replaced formulaic closing tails across all 20 stories with INDEX-faithful endings.
- Removed repeated scene blocks from stories 05, 07, 09, 12, 13, and 14.
- Rebuilt looped final pages in stories 09, 12, and 15.
- Removed editorial rubric language (`cost visible`, `without sermon`, `no praise`)
  from narration and preserved the same meaning through action.
- Reflowed oversized legacy paragraphs without changing deliberate one-line beats.
- Final static audit: no duplicate paragraphs, shared long batch sentences, banned
  scaffolding, modern-voice warnings, or youth-authority failures.

## Vijayanagara peer comparison — 2026-07-20

Matched reads covered forest governance, mint craft, water allocation, palace
building work, and religious service. Each comparison read the opening, a pressure
page, and the ending; batch-wide openings and leakage patterns were also checked.

**Verdict: BELOW_PEER (about 80/100) against Vijayanagara (about 93/100).**

- Maurya openings enter conflict quickly, but 13/20 begin with dialogue and form a
  visible batch template. Vijayanagara varies action, discovery, domestic work, and
  dialogue more naturally.
- Maurya adults often enforce the intended rule. Vijayanagara adults have competing
  material motives: unpaid wages, inherited grievance, household illness, guild
  liability, or institutional fear.
- Maurya endings now preserve distinctive unfinished costs and are the strongest
  part of the repaired batch.
- Maurya middles still over-explain design (`public mark`, `lesson`, `sticky duty`,
  `healing not promised`) and sometimes replay inspections or probation. The broad
  scan found 72 such signals across 19/20 Maurya stories versus 1 signal across
  1/10 Vijayanagara peers.
- Do not publish under the Vijayanagara peer bar until a focused middle-page
  elevation pass removes replay and dramatizes consequence through new events.

## Focused middle repair — 2026-07-20

Priority stories `03`, `07`, `08`, `09`, `14`, and `19` received surgical
middle-page repairs. INDEX beats, names, page count, historical anchors, lasting
costs, and existing endings were preserved.

- Replaced repeated lesson summaries with scene events: a spoiled practice patch,
  a repaired guest bowl, a neighbor-backed grain loan, a contaminated assay cup,
  a deliberately deferred quench, and storm-damaged peg stock.
- Gave supporting adults and workers practical interests that complicate the
  protagonist's choice: delayed caravans, thin household grain, unreliable palace
  stock, buyer confidence, and lost wages.
- Removed remaining editorial labels from these stories (`public mark`, `sticky
  humility`, `unfinished peace`, and related rubric language).
- Made `repair_maurya_endings.py` tail replacement idempotent; repeated runs no
  longer append duplicate summaries.
- Final gate: **20/20 PASS**. Priority scan: zero repeated long sentences, zero
  meaningful duplicate paragraphs, and zero targeted design-leakage phrases.

**Peer verdict:** the six repaired stories are now **NEAR_PEER (about 87/100)**.
The full Maurya batch is improved but remains **BELOW_PEER (about 84/100)** against
the Vijayanagara benchmark (about 93/100), because the untouched stories retain
more uniform dialogue openings and simpler adult motives. Publication remains
pending rather than treating mechanical PASS as literary PASS.

## Commands
```bash
backend/.venv/bin/python scripts/gate_agent_stories.py --empire maurya-empire --expect 20
backend/.venv/bin/python scripts/publish_agent_stories.py --empire maurya-empire --dry-run
backend/.venv/bin/python scripts/publish_agent_stories.py --empire maurya-empire
```
