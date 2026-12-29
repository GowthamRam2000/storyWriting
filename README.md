<div align="center">

# Tales of Indian Empires

**460 illustrated stories from 23 Indian empires, to read or listen to in Tamil and English.**

Entry for the [Sarvam Year-End Hackathon](https://www.sarvam.ai/year-end-hackathon), December 2026

<img src="docs/assets/map.jpg" alt="A 3D map of India in 1263 CE, with the capitals of that year and a timeline of every empire" width="820">

</div>

## Why it exists

Many of us grew up on Tenali Rama and the Panchatantra, and always wanted one more story. Then school turned the same kingdoms into dates to memorise.

This is the book for that child. The stories are about ordinary people inside real empires: a stubborn camel, two neighbours at war over a goat, a king who can't decide what colour to paint his city. They are free to read and free to hear, in the language you grew up with.

## What you can do

| | |
|---|---|
| **Travel** | Drag through 2,500 years on a 3D map, then fly down through the clouds into a capital. |
| **Read** | Turn the pages of an illustrated book by hand, or look inside a painting. |
| **Listen** | The painting fills the screen and slowly moves, and the words light up as they are spoken. |
| **Switch** | Change between Tamil and English for the stories, the narration and the site itself. |
| **Ask** | Lolita the owl answers questions about the story and its history, in the language you ask in. |

<p align="center">
  <img src="docs/assets/listen-tamil.jpg" alt="The listening screen in Tamil, with the spoken line highlighted beside the painting" width="49%">
  <img src="docs/assets/book.jpg" alt="A story open as a book, with a painting on the left page" width="49%">
</p>

## Built with Sarvam

| Sarvam product | What it does here | Code |
|---|---|---|
| **Bulbul v4 Pro** (`bulbul:v4-pro`) | Narrates all 460 stories in both languages, about 229 hours of audio. | [`scripts/narrate_stories.py`](scripts/narrate_stories.py) |
| **Sarvam-105B** (`sarvam-105b`) | Answers readers' questions live, streamed as it writes. | [`reader_qa.py`](backend/app/routers/reader_qa.py), [`sarvam_client.py`](backend/app/services/sarvam_client.py) |
| **Token Factory** (`deepseekv4.1-flash-1214`) | Writes the Tamil stories, proofreads them, and marks how each line should be acted. | [`scripts/narrate_stories.py`](scripts/narrate_stories.py) |

### How a story gets its voice

```
English story ─► Tamil text ─► proofread ─► emotion tags ─► Bulbul v4 Pro ─► audio + line timings
                 └──────── Token Factory ────────┘
```

- **Voices are cast per story.** Roopa tells the English ones. Gokul tells most of the Tamil ones, with Vijay for grave stories and Aravind for eerie ones.
- **Lines are acted.** Sentences are marked happy, sad, angry, afraid, confused, whispered or shouted, with a laugh, sigh or cry where one belongs.
- **Names stay the same.** Each empire has one agreed Tamil spelling for every name, so a character is never spelt or said two ways.
- **Words follow the voice.** Every recording is saved with its line timings, which light up the words and let you tap a line to jump to it.

### How the owl stays honest

- She answers from the story, the page you are on and notes about the empire, and says when historians aren't sure.
- She replies in the script you typed, whether that is Tamil, Hindi, Telugu, Bengali or another Indian language.
- The fixed part of every prompt comes first, so Sarvam's prompt cache can reuse it.
- She is for signed-in adults, with a daily limit. Reading and listening need no account.

### Added during the hackathon

We have been building Tales of Indian Empires for a while. The library, the map and the owl were already here. These parts were added for the hackathon:

- Tamil text for every story and for the site
- Narration of every story in Tamil and English
- The listening screen, with moving paintings and words that follow the voice
- Depth for the rest of the paintings, which is what lets them move

## Tech stack

| Layer | Built with |
|---|---|
| **Frontend** | Next.js 16, React 19, TypeScript, Tailwind CSS 4, Three.js, Framer Motion, Zustand |
| **Backend** | Python 3.14, FastAPI, Pydantic, httpx, structlog |
| **AI, voice and language** | Sarvam Bulbul v4 Pro, Sarvam-105B, DeepSeek V4.1 Flash on Sarvam Token Factory |
| **AI, stories and art** | Claude for the stories, Gemini image models for the paintings |
| **Data** | Firestore, Cloud Storage, Firebase Authentication |
| **Hosting** | Cloud Run |

<p align="center">
  <img src="docs/assets/hampi.jpg" alt="Flying into a 3D model of Hampi at night" width="820">
</p>

## Run it yourself

You need Python 3.14 with [`uv`](https://docs.astral.sh/uv/), Node.js 22 or later, a Firebase project with Authentication and Firestore, a Cloud Storage bucket, and a [Sarvam API key](https://docs.sarvam.ai).

A new setup starts with an empty library. The live site's stories sit in its own database, and the recordings are too large for this repository.

**1. Settings.** Copy the example and fill in your own values.

```bash
cp .env.example .env
```

The website reads its own file. Copy the `NEXT_PUBLIC_*` lines into it:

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

**4. Narration** (optional). This needs `ffmpeg`, runs from the repository root, and uses paid Sarvam credits. The steps and their commands are at the top of [`scripts/narrate_stories.py`](scripts/narrate_stories.py).

### Checks

```bash
cd backend && uv run ruff check app tests && uv run pytest
```

```bash
cd frontend && npm run typecheck && npm run lint && npm run build
```

## Where things are

```
backend/app/        the API: stories, pictures, recordings, accounts and the owl
frontend/           the website: map, library, book and listening screen
scripts/            story checks, publishing and narration
data/agent_stories/ the stories, with a plan for each empire
data/narration/     Tamil text, voice casting, name spellings and emotion tags
docs/               setup, design and writing guides
```

More detail: [Firebase setup](docs/FIREBASE_SETUP.md) · [Design](frontend/DESIGN.md) · [Writing voice](docs/WRITING_VOICE_GUIDE.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Fact and fiction

The empires, places and trades are real. The people in the stories are imagined, and every story is labelled as AI fiction. The stories, paintings, Tamil text and voices are all made with AI.

## Licence

The code is under the [MIT License](LICENSE). The stories, paintings, Tamil text and recordings are not: see [CONTENT-LICENSE.md](CONTENT-LICENSE.md).
