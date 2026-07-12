# Program Application — Indian Empires

Draft answers for a developer / open-source credits program. Edit freely before
submitting. Add real metrics (stars, downloads, threads) here only once they exist —
don't inflate; reviewers verify.

---

## One-paragraph summary

Indian Empires is a working AI storybook product — a FastAPI + LangGraph backend and a
Next.js reader — launching now as a real children's book about ~25 Indian empires. Built
into it is an open method for measuring something the frontier-model ecosystem measures
poorly: **long-form creative writing quality.** Instead of "the prose looks nice" vibes,
expensive human panels, or biased LLM-as-judge setups, it turns "AI slop" into ~700 lines
of deterministic, countable detectors (`story_quality.py`) and scores real multi-model
generations against them — a reproducible, provider-neutral, non-LLM-judge signal for
narrative craft. Credits would fund a controlled multi-model benchmark (including Claude as
the frontier quality anchor) and higher-voice content for the product launch.

---

## Q1 — Project reach & impact / the gap it fills

Indian Empires is a working AI storybook product (FastAPI + LangGraph backend, Next.js
reader) launching now as a real children's book, and — as a by-product — an open method for
measuring something the frontier-model ecosystem currently doesn't measure well:
**long-form creative writing quality.**

**Stage (stated honestly):** this is a fresh public release. There are no download or star
counts to quote yet — the repo is new and the product is at launch. What I can point to is
the artifact and the gap it fills.

**The gap:** frontier-model benchmarks are saturated on code and math, where there's a unit
test. Creative and long-form writing is barely measured — usually by "the prose looks nice"
vibes, expensive human panels, or LLM-as-judge setups that inherit the judge's bias. This
project takes a different route: it operationalizes "AI slop" into ~700 lines of
**deterministic, countable detectors** (`story_quality.py`) — youth-authority-reward
tropes, stock idioms, echoed motifs, modern-voice anachronisms, over-explanation — and
scores real generations against them. That gives the ecosystem a **reproducible,
provider-neutral, non-LLM-judge signal** for narrative craft, plus a corpus of real
multi-model outputs with per-story scorecards.

**The finding driving it:** fluent prose is not storytelling. Across the models tested
(Gemini, GLM, plus early passes on Qwen / Nemotron / DeepSeek), every model writes clean
sentences but struggles to hold an authorial voice over thousands of words — and those
failures are *specific and detectable.* That's what makes creative writing a hard, useful
benchmark for measuring frontier progress, and it's the gap this fills.

It also fills a content gap: historically-grounded children's stories about ~25 Indian
empires — an underserved subject for kids.

---

## Q2 — How I'll use the subscription / credits

Two concrete uses, both already scaffolded in the repo:

**1. The controlled benchmark run.** The pipeline assigns a model per stage via environment
variables, so a clean comparison is one variable away: identical prompts (empire × age band
× craft theme), N samples per model for variance, scored end-to-end by the deterministic
detectors. Credits would fund adding **Claude (Opus 4.8 as the frontier quality anchor,
Haiku 4.5 as a cost/speed contrast)** as first-class entries in that sweep, running it at a
statistically meaningful sample size, and publishing each model's *failure signature*
openly.

**2. Raising the actual product.** Beyond measurement, I'd use Claude in the production
stages where authorial voice matters most — page-writing, story-doctoring, and
adversarial-repair — to lift the children's book itself, which is the reason the project
exists. The benchmark then tells me *whether* it helped, objectively.

Concretely, the budget goes to: the multi-model benchmark sweep, calibrating the detector
suite against human ratings, and generating higher-voice story content for launch. A first
rigorous run is small (tens to a few hundred dollars in tokens); credits let me scale it to
real statistical rigor and keep it running as new models ship.

---

## Q3 — Other info

- **Open source & reproducible.** Code is MIT-licensed; the story/art content is reserved
  (it's a live product). The method — pipeline + detectors + scoring — is free to use and
  extend, and results will be published openly.
- **Provider-neutral by design.** The detectors are model-agnostic and deterministic; every
  model is scored by the same code, so no vendor is advantaged by the methodology. Credit
  sources will be disclosed in the repo, and the independent benchmark runs on my own
  account, not employer infrastructure.
- **Independent / solo maintainer**, actively developing — the repo reflects a full working
  pipeline, not a proposal.
- Happy to share findings back with the community: a rigorous, open creative-writing
  benchmark is exactly the kind of artifact that benefits from being reviewed and pulled
  apart.
