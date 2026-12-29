# Tales of Indian Empires

<img src="docs/assets/hero.png" alt="The home screen: a 3D map of India in 1263 CE with its capitals, above a timeline of empires" width="820">

A web app for reading and listening to illustrated historical fiction, in Tamil and English. Readers explore a 3D map of India through time, open a story as a book, or have it read aloud.

**[Open the live site](https://story-frontend-p7jtbsjp3a-el.a.run.app)**. It's free, and you don't need an account to read or listen.

This README is about the project and its code: how it started, what changed along the way, how it works now, and how to run it.

## How it was developed

**July 2026: a writing pipeline.** The first version was an experiment. Could a chain of language models write a story worth reading? A FastAPI backend passed each draft through outlining, writing, editing and scoring, and a simple Next.js site showed the result. The models wrote clean sentences, but the stories shared the same shapes, voices and endings. We began writing code to catch those faults, which became [`story_quality.py`](backend/app/pipeline/story_quality.py).

**November 2026: a better reader.** Work moved from generating text to the experience of reading it. The interface was redesigned, and the question-and-answer helper learned which page a reader was on and which language they were using.

**December 2026: a rebuild.** Three decisions shaped the code that is here now:

- **The automatic pipeline was removed.** One AI agent now writes, a second one that did not write the text checks it, and nothing is published without a person's approval. The code's job changed from writing to checking.
- **The site became a place to explore.** A 3D map with a timeline replaced the list of titles, with a flight from the map down into each capital.
- **Phones got their own design.** Squeezing the desktop layout onto a small screen didn't work, so phones have separate components for exploring, reading and finishing.

**Late December 2026: two languages and a voice.** The newest work added Tamil throughout, narration in both languages, and a listening screen that keeps the words in step with the voice. These parts were built during the Sarvam Year-End Hackathon.

## How it works

```
                 ┌───────────── Cloud Run ─────────────┐
Browser ───────► │ Next.js site ─────► FastAPI backend │
   ▲             └───────────────────────┬─────────────┘
   │                                     ├─► Firestore       text, accounts, progress
   │                                     ├─► Cloud Storage   pictures, Tamil text, timings
   │                                     └─► Sarvam-105B     answers to questions
   └── recordings, straight from Cloud Storage
```

Narration and Tamil text are made ahead of time by a script, so no reader ever waits for a model to translate or speak.

### Frontend

- **Map:** Three.js with custom shaders. Capitals are modelled by Blender scripts and loaded as small binary files.
- **Reader:** pages turn by hand on both desktop and phone, with separate components for each.
- **Listening:** paragraph timings light up the words, and pressing a paragraph jumps the recording to it.
- **State:** small Zustand stores for the reader, travel between pages, language and theme.
- **Accessibility:** reduced motion, text size, letter shape and spacing are all supported.

The rules behind the interface are in [`frontend/DESIGN.md`](frontend/DESIGN.md).

### Backend

- **API:** FastAPI routers for stories, empires, pictures, accounts, progress and questions.
- **Limits:** [`middleware.py`](backend/app/middleware.py) limits each visitor and counts a story and all its parts once, so opening the audio doesn't cost extra.
- **Questions:** [`reader_qa.py`](backend/app/routers/reader_qa.py) streams each answer. It works out the script a reader typed in, treats story and reader text as untrusted, and keeps the fixed part of the prompt first so it can be cached.

### Sarvam

| Used for | Model | Code |
|---|---|---|
| Narration in Tamil and English | Bulbul v4 Pro | [`narrate_stories.py`](scripts/narrate_stories.py) |
| Answering readers' questions | Sarvam-105B | [`sarvam_client.py`](backend/app/services/sarvam_client.py) |
| Tamil translation, proofreading and emotion tags | DeepSeek V4.1 Flash on Sarvam's API | [`narrate_stories.py`](scripts/narrate_stories.py) |

`narrate_stories.py` runs in steps: fetch, prepare, translate, proof, tag, voice, upload. Each one keeps its finished work, so a stopped run carries on where it left off.

### Quality checks

These run without calling a model:

| Script | What it looks for |
|---|---|
| [`gate_agent_stories.py`](scripts/gate_agent_stories.py) | Length, anachronisms, repeated sentences, reused names |
| [`check_pack_similarity.py`](scripts/check_pack_similarity.py) | Texts whose vocabulary is too close |
| [`check_pack_variety.py`](scripts/check_pack_variety.py) | Narrators, voices and endings used too often, caught at the planning stage |

## What we learned

- **Fluent is not the same as good.** Language models rarely write a bad sentence, but they repeat themselves across a whole collection. That only shows up when you compare many texts at once.
- **Checks should point, not decide.** Editing a text just to satisfy a script makes it worse. Factual errors block publishing; style findings are only places to reread.
- **Separate the writer from the reviewer.** An agent checking its own work misses what a fresh reader sees.
- **Translation needs fixed names.** Without one agreed spelling for each name, a character changes from page to page and the voice says it differently each time.
- **Do slow work early.** Making the speech, translation, picture depth and 3D models in advance keeps the site quick and its running costs low.

## Tech stack

| Layer | Built with |
|---|---|
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS 4, Three.js, Framer Motion, Zustand |
| Backend | Python 3.14, FastAPI, Pydantic, httpx, structlog |
| AI | Sarvam Bulbul v4 Pro, Sarvam-105B, DeepSeek V4.1 Flash, Claude, Gemini |
| Data and accounts | Firestore, Cloud Storage, Firebase Authentication |
| Hosting | Google Cloud Run |
| Tooling | uv, Ruff, pytest, ESLint, GitHub Actions |

## Run it locally

You need Python 3.14 with [`uv`](https://docs.astral.sh/uv/), Node.js 22 or later, a Firebase project with Authentication and Firestore, a Cloud Storage bucket, and a [Sarvam API key](https://docs.sarvam.ai). [Firebase setup](docs/FIREBASE_SETUP.md) covers the Google side. A new setup starts with an empty database.

**1. Settings.** Copy the example and fill in your own values. The website reads its own file, so copy the public lines across.

```bash
cp .env.example .env
```

```bash
grep '^NEXT_PUBLIC_' .env > frontend/.env.local
```

**2. Backend**, at http://localhost:8000

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

**3. Frontend**, at http://localhost:3000

```bash
cd frontend
npm install
npm run dev
```

**4. Narration** (optional). This needs `ffmpeg` and paid Sarvam credits. The commands are at the top of [`narrate_stories.py`](scripts/narrate_stories.py).

### Checks

GitHub Actions runs these on every pull request.

```bash
cd backend && uv run ruff check app tests && uv run pytest
```

```bash
cd frontend && npm run typecheck && npm run lint && npm run build
```

## Code layout

```
backend/app/routers/      API endpoints
backend/app/services/     Firestore, storage, Sarvam and Gemini clients
backend/app/pipeline/     text quality checks
backend/tests/            backend tests
frontend/app/             pages
frontend/components/      map, reader, listening screen and phone layouts
frontend/stores/          shared state
frontend/scripts/         3D capitals, covers and picture depth
scripts/                  checks, publishing and narration
docs/                     setup, API and design notes
```

See also [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md).

## Licence

The code is under the [MIT License](LICENSE). The creative content is not: see [CONTENT-LICENSE.md](CONTENT-LICENSE.md).
