# Mysore Story Task Handoff

## Current state

- Text batch complete: 20 stories in `data/agent_stories/mysore/`.
- Page range: 7–9 pages per story, within the approved 7–11 range.
- Mechanical gate: 20/20 PASS with no batch issues.
- Literary gate: 20 PASS, 0 WATCH, 0 REVISE, 0 FAIL.
- Comparison standard: established Mysore pilot plus Gupta and Rashtrakuta peers.
- Images generated: 0.
- Stories published: 0.
- Next action: user review of the text batch before image generation or publishing.

Read:

- `data/agent_stories/mysore/PROGRESS.yaml`
- `data/agent_stories/mysore/QUALITY_REPORT.json`
- `data/agent_stories/mysore/FINAL_LITERARY_REVIEW.md`
- `.cursor/skills/agent-story-author/SKILL.md`
- `.cursor/skills/story-batch-efficiency/SKILL.md`

## Efficiency incident

The user reports that this batch created 28 subagents and consumed about 55% of
the weekly usage allowance. The quality work did not require that many unique
agent instances.

### Why it happened

1. “Multi-agent waves” was treated as permission to create new workers for
   individual stories and later stages. A wave should have been a scheduling
   boundary for a persistent team.
2. The batch expanded from 10 to 20 stories without rebasing the dispatch plan.
   The earlier story-per-agent pattern continued after the scope doubled.
3. New agents repeatedly paid the context cost of loading the authoring skill,
   quality bar, INDEX contract, writer packet, and peer standard.
4. Critique, repair, and re-review were sometimes modeled as new roles instead
   of follow-up turns for one persistent critic and the original writers.
5. The old handoff said “avoid excessive agents” and “at most one small
   research/critique subagent,” but it did not define a lifetime unique-spawn
   cap for an explicitly requested multi-agent prose pipeline.
6. The pipeline tracked story and wave progress, but not unique agents created
   or remaining agent budget. The late reuse of the same Wave 6/7 agents was
   the correct pattern, but the expensive dispatches had already occurred.

Mechanical gates and independent literary review were necessary. Recreating
agents and their context was not.

## Binding prevention rule

For future multi-story work, follow
`.cursor/skills/story-batch-efficiency/SKILL.md`:

- Default cap: 4 unique subagents for the entire batch.
- Stable roster: one L4 architect/critic and up to three L3 writers.
- Assign writers persistent lanes; for 20 stories, use 7/7/6 or similar.
- Reuse agents across all waves with follow-up tasks.
- Send repairs back to the original writer.
- Run shell gates, metadata edits, progress updates, and report assembly in the
  root; never create agents for those tasks.
- Use bounded file references and minimal context forks.
- Record the cap, stable roster, and unique-spawn count in `PROGRESS.yaml`
  before the first dispatch.
- Exceed the cap only on an explicit user request for a larger agent count or a
  separately approved, documented exception.

For a comparable 20-story batch, the expected roster is 4 unique subagents, not
20–28. Follow-up turns may be numerous; agent instances must remain stable.
