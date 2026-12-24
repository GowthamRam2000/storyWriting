# benchmark/

Real output from the retired Indian Empires generation pipeline, rendered for reading and review.

This directory is the "show, don't tell" half of the project's [main argument](../README.md):
that long-form creative writing is a usable, *objective* benchmark for frontier models, because
its failures are specific and countable.

## What's here

- **[SCORECARD.md](SCORECARD.md)** — a table across the samples: overall QA, literary, and
  adversarial scores, plus how many defects the detectors flagged. Start here.
- **[samples/](samples/)** — each story in full, followed by:
  - its **objective scorecard** (historical / tone / coherence / continuity / literary /
    adversarial / QA), and
  - **what the detectors flagged** — the specific, named defects caught in that story.

## How to read the numbers

Every score here was recorded **at generation time** by the pipeline's QA and adversarial
passes — nothing was scored after the fact for this repo. Scores run 0–1.

The deterministic prose detectors — the part that makes "quality" objective rather than a vibe —
live in [`../backend/app/pipeline/story_quality.py`](../backend/app/pipeline/story_quality.py).
Each detector targets one known AI-writing failure mode (repeated anchor phrases, stock idioms,
the youth-authority-reward arc, modern-voice anachronism, over-explanation, and so on). A flag is
not an opinion; it's a match against a named pattern.

## Honest caveats

- This is a **curated slice**, chosen to show the scoring in action across empires — not a
  controlled model comparison. Per-story model attribution across historical runs is informal.
- Infra has been stripped: the original outputs carried signed image URLs and project
  identifiers; those are removed here. Only the creative text and the scores remain.
- The rigorous, controlled multi-model comparison is [roadmap](../README.md#roadmap), gated on
  API budget — not yet done.
