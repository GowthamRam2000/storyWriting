<div align="center">

# Indian Empires — and what building it taught us about benchmarking frontier models

**An illustrated storybook built with AI, and the accidental benchmark we found inside it.**

<img src="docs/assets/hero.png" alt="Indian Empires — illustrated stories" width="720">

</div>

---

## Two things at once

This repository is two things, and the second one surprised us more than the first.

1. **A real product.** [Indian Empires](#the-product) is an illustrated storybook for readers of all ages — historically grounded short stories set in the Chola, Pandya, Maurya, Gupta, Maratha, and two dozen other Indian empires and dynasties. It runs a FastAPI + LangGraph generation pipeline behind a Next.js reader, and it is going live as an actual book anyone can read.

2. **An objective benchmark for creative writing** — which we did not set out to build. We set out to write *good* stories. In the attempt we learned that frontier models can't yet do that reliably, that their failures are surprisingly *specific*, and that specificity is exactly what makes long-form creative writing one of the better underused benchmarks for measuring frontier progress. This README is mostly about that.

## Built with GPT Sol and GPT Terra

Indian Empires also became an experiment in **human-directed, multi-agent creative work**. Two specialized GPT collaborators played distinct roles in the curated authoring path:

- **GPT Sol — story architect and lead writer.** Sol helped turn an empire, occupation, place, and historical constraint into a complete dramatic premise; drafted and repaired long-form prose; and protected character motivation, scene momentum, and earned endings across multiple pages.
- **GPT Terra — adversarial editor and verifier.** Terra challenged convenient plot turns, continuity gaps, period-breaking language, weak emotional payoffs, repeated AI phrasing, political or religious sensitivity, and illustrations that did not match their scenes.

They were not asked to agree with each other. Sol's work had to survive Terra's critique, deterministic quality gates, and a final human read before publication. Failed drafts were repaired surgically or rejected rather than published merely because they were fluent.

This is separate from the configurable production generation pipeline described below. Sol and Terra were **creative collaborators used during selected agent-authored and editorial batches**, not hidden runtime dependencies. The design, division of responsibility, safeguards, and limitations are documented in **[docs/AI_COLLABORATION.md](docs/AI_COLLABORATION.md)**.

---

## The thing we actually found

We started from an earnest place: use the best models available to write children's stories worth keeping. Models are *famous* for prose. This should have been easy.

It was not. The central finding, stated plainly:

> **Fluent prose is not storytelling.** Every frontier model writes clean, even beautiful, sentences. Almost none of them can tell a 3,000-word story that holds a single voice, lets a character actually change, builds and releases tension, and ends on something *earned* instead of a moral stapled to the last page.

Sentence-level fluency is saturated. It's a solved problem and therefore a *bad* discriminator between models. Story-level craft is not solved — and the gap between the two widens precisely as models get better at the surface. That gap is where the signal is.

### Why this makes a good *objective* benchmark

"Good writing is subjective" is the reflexive objection. It's also wrong in the way that matters here, because you don't have to measure *good*. You measure *bad* — and **bad AI writing has a fingerprint**:

- the **youth-authority-reward** arc: the child teaches the adults, everyone nods, order is restored;
- **stock idioms** and dead metaphors reached for on autopilot;
- a **motif echoed** until it's wallpaper ("the light from the doorway," four times);
- every thread **tied off with a lesson**;
- **modern therapy-speak** in a ninth-century mouth;
- the **"it wasn't just X, it was Y"** cadence, over and over;
- dialogue-tag tics, repeated anchor phrases, over-explanation of its own imagery.

These are *enumerable*. Once you can **name** a tell, you can **count** it — and counting is objective. This repo does exactly that: [`backend/app/pipeline/story_quality.py`](backend/app/pipeline/story_quality.py) is ~700 lines of deterministic detectors, one per failure mode. It is taste, operationalized.

Four properties make this a good benchmark, not just a vibe:

| Property | Why it matters |
|---|---|
| **Failure is machine-detectable** | A single glaring tell (`"set the bow down"` ×4) is instantly, automatically disqualifying. |
| **Success is expensive to fake** | A story with *no* tells **and** a real voice can only come from a model that genuinely has the capability. The asymmetry is the point. |
| **It can't be gamed or memorized** | There's no test set to leak. Every prompt — an empire, a craft, an age band — is a fresh generation with no answer key to overfit. |
| **It measures what we care about** | Sustained coherence, restraint, theory of mind, and taste over thousands of tokens — capabilities that matter well beyond fiction, and that code/math evals barely touch. |

### See it, don't take our word for it

The [`benchmark/`](benchmark/) directory has real pipeline output. Each sample shows the **story**, its **objective scorecard** (recorded at generation time, not added after the fact), and the **specific defects the detectors caught**:

→ **[benchmark/SCORECARD.md](benchmark/SCORECARD.md)**

| Story | Empire | QA | Literary | Adversarial | Flags |
|---|---|---|---|---|---|
| [The Ink of the Bitter Neem](benchmark/samples/the-ink-of-the-bitter-neem.md) | Pandya | 0.94 | 0.94 | 0.88 | 5 |
| [The Pearl-Driller's Breath](benchmark/samples/the-pearl-driller-s-breath.md) | Pandya | 0.94 | 0.94 | 0.82 | 12 |
| [The Copper Charter of Kudamukku](benchmark/samples/the-copper-charter-of-kudamukku.md) | Chola | 0.91 | — | — | 0 |

---

## How you drag a frontier model up to "publishable"

The other half of the finding: it took a **pipeline, not a prompt**. You cannot ask a model for a great story and get one. What worked was a multi-stage, **hybrid multi-model** assembly line, each stage gated by the detectors:

```
outline  →  outline-review  →  page-writing  →  story-doctor  →  line-edit
   →  AI-prose-pass  →  adversarial-repair  →  QA scoring  →  illustration
```

Different stages run on different models, because different models are good at different jobs. The full, annotated stage-to-model mapping lives in **[`backend/cloudrun.env.example.yaml`](backend/cloudrun.env.example.yaml)** — that file is worth reading as documentation of the pipeline. The knob you turn to *benchmark a model on one job in isolation* (say, page-writing) is a single `*_MODEL` variable.

The fact that it takes this much scaffolding to lift a frontier model to "children's-book publishable" **is itself the result.**

### Models evaluated so far

Honest about where this stands:

- **Configured and run in the current pipeline:** `gemini-3.5-flash` (outline / story-writing / QA) and `glm-5.2` (page-writing / doctoring / line-edit / prose-pass / adversarial-repair).
- **Early, informal, hands-on impressions:** Nemotron 3 Super, Qwen, and DeepSeek were tried during exploration but **not** in controlled A/Bs — treat any comparison as anecdotal for now.
- **Not yet done:** a rigorous, controlled multi-model run on identical prompts, scored end-to-end by the detectors, producing a real leaderboard. That's the roadmap below — it's gated on **API budget and time**, not on the method. The method is already here.

> ⚠️ This is **not** a finished leaderboard. Model attribution across historical runs is informal. What *is* solid and reproducible is the detector suite and the scoring pipeline. The invitation is to bring compute and make the comparison rigorous.

---

## <a name="the-product"></a>The product

Indian Empires is a working full-stack app, not a demo:

- **Backend** — FastAPI + LangGraph orchestration (`backend/app/pipeline/`), Gemini/Vertex for text and Imagen for illustration, Firestore + Cloud Storage for persistence, deployed on Cloud Run.
- **Frontend** — a Next.js reader with a page-turning book UI, auth, and progress tracking.
- **Content** — ~25 empires with historically researched fact sheets (`scripts/empire_fact_sheets/`) and a house style codified in [`docs/WRITING_VOICE_GUIDE.md`](docs/WRITING_VOICE_GUIDE.md).

## Repository layout

```
backend/
  app/pipeline/        generator, graph, nodes, prompts, story_quality  ← the engine
  app/services/        llm/gemini/ollama/imagen/sarvam clients, firestore, storage
  app/routers/         stories, images, reader_qa
backend/cloudrun.env.example.yaml   ← the hybrid pipeline, documented as config
frontend/              Next.js reader app
benchmark/             curated real output + objective scorecards   ← start here
scripts/               generation scripts + per-empire fact sheets
docs/                  architecture, API spec, writing-voice guide
```

## Running it locally

### Prerequisites

- Python 3.14 and [`uv`](https://docs.astral.sh/uv/)
- Node.js 22+
- A Firebase project with Authentication and Firestore
- A Google Cloud project with Vertex AI and Cloud Storage enabled
- Optional provider credentials for the model routes you enable

**Backend** (Python 3.14, [uv](https://docs.astral.sh/uv/)):

```bash
cd backend
uv sync
cp cloudrun.env.example.yaml cloudrun.env.yaml   # then fill in your own values
uv run uvicorn app.main:app --reload
```

**Frontend** (Node 22):

```bash
cd frontend
npm install
npm run dev
```

Configuration is entirely environment-driven — see [`.env.example`](.env.example) for the full list of keys (Firebase, Vertex/Gemini, GCS, Sarvam). No secret is committed; you supply your own.

For a deeper setup and operating guide, see:

- [Architecture](docs/ARCHITECTURE.md)
- [Firebase setup](docs/FIREBASE_SETUP.md)
- [API specification](docs/API_SPEC.md)
- [AI collaboration: GPT Sol and Terra](docs/AI_COLLABORATION.md)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)

## Roadmap

- [ ] Controlled multi-model benchmark: identical prompts, one variable, detector-scored end to end.
- [ ] Publish per-model **failure signatures** — the characteristic way each model breaks.
- [ ] Expand the detector suite and calibrate it against human judgments.
- [ ] Grow empire coverage and ship the reader.

## License

- **Code** is released under the [MIT License](LICENSE).
- **Creative content is not.** The story text, generated illustrations, and empire artwork in `benchmark/`, `frontend/public/`, and the live product are © the author, all rights reserved — see [CONTENT-LICENSE.md](CONTENT-LICENSE.md). The stories are a product; please don't redistribute them. The *method* — the pipeline and the detectors — is yours to use and extend.

## A note to reviewers

If you're here to poke holes: good. The most useful pushback is on the **detectors** — which failure modes are missing, which fire falsely, and whether the scores track your own read of the prose. Open an issue. And if you have the API budget to run the controlled comparison we haven't, that's the contribution this repo most wants.
