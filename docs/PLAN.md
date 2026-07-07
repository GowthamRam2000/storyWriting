# Story Book: Indian Empires — Comprehensive Build Plan

## Overview
Build a beautiful, AI-powered story book web application featuring ~60 historical Indian empires (Cholas, Pandyas, Mauryas, Mughals, etc.), with 20 independent short stories per empire. Each story is 10 pages, ~1,000 words per page, with strategically placed Raja Ravi Varma-style portrait illustrations on pages 1, 4, and 7. Target audience: ages 8–16.

## Technology Stack (Latest 2026)

### Backend
- **FastAPI** `^0.115.0` — async Python API framework
- **LangGraph** `^0.3.0` — multi-pass agent orchestration for story QA pipeline
- **Pydantic** `^2.11.0` — data validation
- **Firebase Admin SDK** `^6.7.0` — Firestore & Cloud Storage
- **httpx** `^0.28.0` — async HTTP client for external APIs
- **uvicorn** `^0.34.0` — ASGI server
- **pydantic-settings** `^2.8.0` — environment configuration
- **structlog** `^25.1.0` — structured logging
- **prometheus-client** `^0.21.0` — metrics
- **python-multipart** `^0.0.20` — form data handling
- **tenacity** `^9.1.0` — retry logic for external API calls

### Frontend
- **Next.js 15** (App Router) — React 19, RSC (React Server Components), PPR (Partial Prerendering)
- **Tailwind CSS 4** — styling
- **shadcn/ui** — accessible, beautiful UI components
- **Framer Motion** — page-turn animations, transitions
- **next-auth-firebase** or custom Firebase Auth integration
- **Google Fonts**: Noto Serif (story body), Noto Sans (UI), Kalam (decorative headings)

### AI / Generation Services
- **DeepSeek V4 Pro** (via Ollama Cloud / OpenRouter) — story generation
- **Google Imagen 4** (via Vertex AI) — Raja Ravi Varma-style portrait illustrations
- **LangGraph subgraphs** — QA review pipeline with multiple specialized agents

### Infrastructure & Storage
- **Firebase Firestore (Native Mode)** — story metadata, user profiles, progress, bookmarks
- **Google Cloud Storage** — generated images (PNG), static assets
- **Firebase Authentication** — email/password, Google OAuth, anonymous auth
- **GCP Vertex AI** — image generation endpoint
- **Cloud CDN** (via Cloud Storage) — image delivery

### DevOps & Tooling
- **uv** `^0.6.0` — Python dependency management & virtual env
- **Docker** + **docker-compose** — local development
- **GitHub Actions** — CI/CD
- **Vercel** — frontend hosting
- **Google Cloud Run** — FastAPI backend hosting

---

## Project Structure

```
story/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI entry point
│   │   ├── config.py               # Pydantic settings (env vars)
│   │   ├── dependencies.py         # FastAPI DI container
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── health.py
│   │   │   ├── auth.py             # Firebase auth verification
│   │   │   ├── stories.py          # CRUD + list + read
│   │   │   ├── empires.py          # Empire metadata
│   │   │   ├── generation.py       # Trigger batch generation
│   │   │   └── images.py           # Image proxy / presigned URLs
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── firestore.py        # Firestore client wrapper
│   │   │   ├── storage.py          # GCS client wrapper
│   │   │   ├── auth_service.py     # Firebase auth verification
│   │   │   ├── deepseek_client.py  # Ollama Cloud / OpenRouter client
│   │   │   ├── imagen_client.py    # Vertex AI Imagen 4 client
│   │   │   └── cache.py            # In-memory + Redis cache layer
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── graph.py            # LangGraph orchestration
│   │   │   ├── nodes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── story_writer.py      # DeepSeek story generation
│   │   │   │   ├── historical_qa.py     # Historical accuracy reviewer
│   │   │   │   ├── age_appropriate_qa.py # Age-appropriateness reviewer
│   │   │   │   ├── coherence_qa.py       # Narrative coherence reviewer
│   │   │   │   ├── image_prompt_gen.py  # Image prompt generator
│   │   │   │   ├── image_prompt_qa.py   # Image prompt quality reviewer
│   │   │   │   ├── image_generator.py   # Google Imagen 4 caller
│   │   │   │   └── publisher.py         # Save to Firestore + GCS
│   │   │   └── state/
│   │   │       └── story_state.py  # TypedDict for LangGraph state
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── empire.py
│   │   │   ├── story.py
│   │   │   ├── page.py
│   │   │   └── user.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── prompts.py          # System prompts for agents
│   ├── tests/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── pyproject.toml
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx                # Landing / empire grid
│   │   ├── (auth)/
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── empire/
│   │   │   └── [empireId]/
│   │   │       ├── page.tsx        # Empire detail + story list
│   │   │       └── story/
│   │   │           └── [storyId]/
│   │   │               └── page.tsx # Story reader (page-flip)
│   │   ├── api/
│   │   │   └── ...                 # Next.js API routes (if needed)
│   │   └── globals.css
│   ├── components/
│   │   ├── ui/                     # shadcn components
│   │   ├── story-reader/
│   │   │   ├── PageFlip.tsx
│   │   │   ├── StoryPage.tsx
│   │   │   └── ProgressBar.tsx
│   │   ├── empire/
│   │   │   ├── EmpireCard.tsx
│   │   │   └── EmpireGrid.tsx
│   │   └── layout/
│   │       ├── Navbar.tsx
│   │       └── Footer.tsx
│   ├── lib/
│   │   ├── firebase.ts             # Firebase client init
│   │   ├── api.ts                  # Backend API client
│   │   └── utils.ts
│   ├── public/
│   │   └── ...                     # Static assets, favicons
│   ├── next.config.ts
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── package.json
├── scripts/
│   ├── generate_empires.py         # Seed empire metadata
│   ├── batch_generate.py           # Orchestrate batch story generation
│   └── backfill_images.py          # Re-generate images if needed
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API_SPEC.md
│   └── DEPLOYMENT.md
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
├── pyproject.toml                  # Root uv workspace config
└── README.md
```

---

## Data Models

### Empire
```python
class Empire(BaseModel):
    id: str                          # slug: "chola-empire"
    name: str                        # "Chola Empire"
    name_tamil: str | None           # Local language name
    time_period: str                 # "c. 300 BCE – 1279 CE"
    region: str                      # "South India"
    capital: str | None
    overview: str                    # 2-3 paragraph summary for ages 8-16
    tags: list[str]                  # ["maritime", "temple-architecture", "bronze"]
    story_count: int                 # 20
    cover_image_url: str | None      # Empire cover image
    created_at: datetime
    updated_at: datetime
```

### Story
```python
class Story(BaseModel):
    id: str                          # slug: "the-bronze-merchant-of-tanjore"
    empire_id: str
    title: str
    subtitle: str | None
    genre_tags: list[str]            # ["adventure", "friendship", "mystery"]
    target_age: int                  # 8-16
    estimated_read_time_min: int
    pages: list[Page]
    summary: str                     # 1-paragraph teaser
    cover_image_url: str | None
    qa_score: float                  # 0.0 - 1.0 aggregate from agents
    qa_reports: list[QaReport]       # Per-agent feedback
    generation_status: str            # pending | generating | qa_review | approved | published | failed
    created_at: datetime
    updated_at: datetime
```

### Page
```python
class Page(BaseModel):
    number: int                      # 1-10
    content: str                     # ~1,000 words
    image_url: str | None            # Image for this page
    image_placement: str | None      # "full-bleed" | "inline" | "sidebar"
    image_description: str | None    # Alt text / prompt used
    word_count: int
```

### QaReport
```python
class QaReport(BaseModel):
    agent_name: str                  # "historical_qa" | "age_appropriate_qa" | ...
    score: float                     # 0.0 - 1.0
    passed: bool
    feedback: str | None
    suggested_revisions: list[str] | None
    timestamp: datetime
```

### UserProgress (Firestore)
```python
class UserProgress(BaseModel):
    user_id: str
    story_id: str
    last_page_read: int
    is_completed: bool
    bookmarks: list[int]              # Bookmarked page numbers
    notes: list[UserNote]
    updated_at: datetime
```

---

## LangGraph Multi-Pass QA Agent Pipeline

```
[Start]
  │
  ▼
[Story Writer Node]
  │  └─→ Calls DeepSeek V4 Pro with structured prompt
  │      Empire context + genre seed + age target + page count
  │      Output: Story draft (title, 10 pages, summary)
  │
  ▼
[Parallel QA Review Gate]
  │  ├─→ [Historical Accuracy Agent]
  │  │      Model: DeepSeek V4 Pro (or Qwen3 latest from Ollama Cloud)
  │  │      Checks: Dates, names, events, customs, architecture, attire
  │  │      Pass threshold: ≥ 0.85
  │  │
  │  ├─→ [Age-Appropriateness Agent]
  │  │      Model: Qwen3 latest / Llama 4 (from Ollama Cloud)
  │  │      Checks: Language complexity, violence level, themes, vocabulary
  │  │      Pass threshold: ≥ 0.90
  │  │
  │  └─→ [Narrative Coherence Agent]
  │         Model: Qwen3 latest (from Ollama Cloud)
  │         Checks: Plot holes, character consistency, pacing, engagement
  │         Pass threshold: ≥ 0.85
  │
  ▼
[QA Aggregator Node]
  │  └─→ If all pass → proceed
  │      If any fail → route to [Revision Loop] (max 3 iterations)
  │      If max iterations exceeded → mark failed, log for manual review
  │
  ▼
[Image Prompt Generator Node]
  │  └─→ For pages 1, 4, 7:
  │      Analyze page content → generate detailed Imagen 4 prompt
  │      Style directive: "Raja Ravi Varma oil painting style,
  │        rich saturated colors, classical Indian composition,
  │        dramatic lighting, highly detailed, 4K"
  │      Subject: extract characters, setting, key moment
  │
  ▼
[Image Prompt QA Node]
  │  └─→ Review prompt for:
  │      - Historical accuracy of depicted elements (attire, architecture)
  │      - Age-appropriateness of depicted scene
  │      - Artistic coherence with story tone
  │      Pass threshold: ≥ 0.85
  │
  ▼
[Image Generator Node]
  │  └─→ Call Google Imagen 4 (Vertex AI) with validated prompt
  │      Output: PNG 1024×1024 or 1024×1536 (portrait)
  │      Upload to GCS bucket `storybook-images/`
  │      Store public URL in story document
  │
  ▼
[Publisher Node]
  │  └─→ Save story to Firestore `stories/{storyId}`
  │      Save images to GCS with structured path:
  │        `images/{empireId}/{storyId}/page-{n}.png`
  │      Update empire story_count, generation_status = "published"
  │
  ▼
[End]
```

### Revision Loop
If QA agents flag issues:
1. Collect all failure feedback into a single revision prompt
2. Route back to Story Writer Node with revision context
3. Increment revision counter
4. Re-run QA pipeline
5. If 3rd revision still fails → mark `failed`, save to `failed_stories/` collection for manual review

---

## API Design (FastAPI)

### Public Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/api/v1/empires` | List all empires (paginated) |
| GET | `/api/v1/empires/{empireId}` | Get empire detail |
| GET | `/api/v1/empires/{empireId}/stories` | List stories for empire |
| GET | `/api/v1/stories/{storyId}` | Get full story (pages included) |
| GET | `/api/v1/stories/{storyId}/pages/{pageNum}` | Get single page |
| GET | `/api/v1/images/{imagePath}` | Proxy / presigned URL for image |
| POST | `/api/v1/auth/verify` | Verify Firebase ID token |

### Authenticated Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/me/progress` | Get all user progress |
| POST | `/api/v1/me/progress` | Update reading progress |
| POST | `/api/v1/me/bookmarks` | Toggle bookmark |
| GET | `/api/v1/me/bookmarks` | List bookmarked stories |

### Admin / Generation Endpoints (API key protected)
| Method | Path | Description |
|--------|------|-------------|
| POST | `/admin/generate/empire/{empireId}` | Trigger story generation for one empire |
| POST | `/admin/generate/batch` | Trigger batch generation |
| GET | `/admin/generate/status/{jobId}` | Check generation job status |
| GET | `/admin/qa/queue` | View pending QA queue |
| POST | `/admin/qa/override` | Manually approve/reject a story |

---

## Frontend Design

### Pages
1. **Landing Page (`/`)**
   - Hero: animated book opening, tagline
   - Featured empires carousel (6 empires)
   - Age selector (8-10, 11-13, 14-16) filters content
   - Search bar (by empire, story title, genre)

2. **Empire Grid (`/empires`)**
   - Filterable grid of empire cards
   - Each card: cover image, name, time period, region, story count
   - Hover: brief overview tooltip

3. **Empire Detail (`/empire/{empireId}`)**
   - Header: empire name, time period, region, cover image
   - Tabs: Overview | Stories | Timeline
   - Story list: cards with title, teaser, read time, age badge

4. **Story Reader (`/empire/{empireId}/story/{storyId}`)**
   - **Page-flip animation** (Framer Motion or CSS 3D transforms)
   - Left/right arrow navigation or swipe on mobile
   - **Page layout variants**:
     - Text-only pages: centered readable column, Noto Serif, generous line-height
     - Image pages (1, 4, 7): full-bleed Raja Ravi Varma illustration with text overlay or sidebar
   - Progress bar at bottom
   - Bookmark button
   - Text-to-speech integration (Web Speech API)
   - Font size toggle
   - Dark/light mode

5. **Auth Pages**
   - Login / Register with Firebase Auth
   - Anonymous browsing allowed (prompt signup to save progress)

### UI Theme
- **Primary**: Deep saffron `#FF9933`, India green `#138808`, Navy blue `#000080`
- **Background**: Warm parchment `#FDF5E6` for reader, clean white for browsing
- **Typography**: Noto Serif for story text, Noto Sans for UI, Kalam for decorative headings
- **Decorative elements**: Mandala patterns, lotus motifs (SVG), subtle page texture overlay

---

## Image Generation Strategy

### Style Prompt Template
```
"Raja Ravi Varma oil painting style, classical Indian royal court scene,
dramatic chiaroscuro lighting, rich jewel tones (saffron, emerald, sapphire),
intricate silk garments with gold zari borders, traditional South Indian temple
architecture in background, highly detailed faces with expressive eyes,
papyrus texture border, 4K, masterpiece quality"
```

### Placement Strategy
- **Page 1**: Cover illustration — introduces the main character(s) and setting
- **Page 4**: Mid-story turning point — dramatic moment, conflict escalation
- **Page 7**: Climax or emotional peak — highest visual drama

### Image Dimensions
- Portrait pages: `1024 × 1536` (2:3)
- Landscape/full-bleed: `1536 × 1024` (3:2)
- Square inline: `1024 × 1024`

### Storage Path Convention
```
gs://storybook-images/
  {empireId}/
    {storyId}/
      cover.png
      page-1.png
      page-4.png
      page-7.png
```

---

## Firestore Schema

```
empires/{empireId}          → Empire document
stories/{storyId}           → Story document (pages array embedded)
users/{userId}              → User profile
progress/{userId}_{storyId} → UserProgress document
bookmarks/{userId}          → Subcollection: storyId → {pageNumbers: []}
failed_stories/{storyId}    → Failed generation log
jobs/{jobId}                → Batch generation job metadata
```

### Indexes Required
- `stories`: `empire_id` (asc) + `target_age` (asc)
- `stories`: `empire_id` (asc) + `qa_score` (desc)
- `progress`: `user_id` (asc) + `updated_at` (desc)

---

## Batch Generation Orchestration

Given the volume (60 empires × 20 stories = 1,200 stories; each ~10 pages + 3 images), generation will be phased:

### Phase 1: Seed Empires (Week 1)
- Manually curate 60 empire records with accurate metadata
- Validate historical time periods, capitals, key facts

### Phase 2: Pilot Batch (Week 1-2)
- Select 3 representative empires (e.g., Chola, Maurya, Mughal)
- Generate 5 stories each (15 total)
- Full QA pipeline with manual spot-check
- Refine prompts, adjust QA thresholds

### Phase 3: Rolling Batch Generation (Weeks 2-8)
- Process 3-5 empires per week (~60-100 stories/week)
- Queue-based worker (Cloud Run job or local script with backoff)
- Store intermediate state in Firestore `jobs/` collection
- Monitor cost, adjust rate limits for DeepSeek / Imagen APIs

### Phase 4: Backfill & Polish (Week 9)
- Re-run failed stories (max 2 retries)
- Generate missing images
- Add cover images for empires

---

## Authentication & Authorization

### Firebase Auth Flow
1. Frontend: `firebase.auth().signInWithPopup(googleProvider)` or email/password
2. Receive Firebase ID token (JWT)
3. Send token in `Authorization: Bearer <token>` header to FastAPI
4. Backend: verify with `firebase_admin.auth.verify_id_token()`
5. Extract `uid`, create/update user doc in Firestore

### Roles
- `reader` (default): read stories, save progress, bookmarks
- `admin`: trigger generation, override QA, view analytics

---

## Deployment Architecture

### Backend: Google Cloud Run
- Containerize FastAPI app with Dockerfile
- Deploy to Cloud Run (auto-scaling, max 100 instances)
- Environment variables via Cloud Run secrets
- Connect to Firestore (Native mode) in same region

### Frontend: Vercel
- Next.js 15 App Router deployed to Vercel
- ISR (Incremental Static Regeneration) for empire/story pages
- Edge functions for auth middleware
- Image optimization via `next/image` + Cloud CDN

### Storage: Google Cloud Storage
- Bucket: `storybook-images-{projectId}`
- Lifecycle: none (images are permanent assets)
- CORS: allow `https://storybook.vercel.app`
- Public access: yes, with signed URLs for upload

### Database: Firestore Native
- Region: same as Cloud Run (e.g., `us-central1`)
- Backup: scheduled export to GCS bucket
- Security rules: allow read for authenticated users, write only for backend service account

---

## Environment Variables (.env)

```bash
# Firebase / GCP
GCP_PROJECT_ID=your-project-id
GCP_REGION=us-central1
FIRESTORE_DATABASE=(default)
GCS_BUCKET_NAME=storybook-images-your-project-id

# Firebase Admin SDK (service account JSON path or inline)
FIREBASE_ADMIN_SDK_KEY_PATH=/secrets/firebase-admin-sdk.json

# DeepSeek / Ollama Cloud
DEEPSEEK_API_KEY=sk-...
DEEPSEEK_BASE_URL=https://api.openrouter.ai/api/v1  # or Ollama Cloud endpoint
DEEPSEEK_MODEL=deepseek/deepseek-v4-pro

# Google Imagen 4 (Vertex AI)
VERTEX_AI_PROJECT_ID=your-project-id
VERTEX_AI_LOCATION=us-central1
VERTEX_IMAGEN_MODEL=imagen-4.0-generate-002

# Ollama Cloud (for QA agents)
OLLAMA_CLOUD_API_KEY=sk-...
OLLAMA_CLOUD_BASE_URL=https://api.ollama.cloud/v1
QA_AGENT_MODEL=qwen3:latest  # or llama4:latest

# App
APP_ENV=production
APP_SECRET_KEY=...
API_RATE_LIMIT=100/minute
LOG_LEVEL=INFO
```

---

## Cost Estimates (Monthly, full content generated)

| Service | Unit | Qty | Est. Cost |
|---------|------|-----|-----------|
| DeepSeek V4 Pro (OpenRouter) | ~$0.003/1K input tokens | 1,200 stories × ~15K tokens | ~$60 |
| Google Imagen 4 | ~$0.04/image | 1,200 stories × 3 images | ~$144 |
| Firestore (reads) | $0.06/100K | ~5M reads | ~$3 |
| Firestore (writes) | $0.18/100K | ~50K writes | ~$0.09 |
| Cloud Storage | $0.020/GB | ~50GB images | ~$1 |
| Cloud Run | $0.00002400/vCPU-s | Light usage | ~$5 |
| Vercel Pro | $20/mo flat | 1 project | ~$20 |
| **Total** | | | **~$230 one-time** + **~$30/mo hosting** |

---

## Implementation Phases

### Phase 0: Foundation (Days 1-3)
1. Initialize monorepo: `uv init` backend, `npx create-next-app@latest` frontend
2. Set up Docker, docker-compose for local dev
3. Configure Firebase project, Firestore Native, Cloud Storage bucket
4. Set up CI/CD scaffolding (GitHub Actions)
5. Add `.env.example`, `.gitignore`, `README.md`

### Phase 1: Backend Core (Days 4-8)
1. FastAPI skeleton with `main.py`, `config.py`, `dependencies.py`
2. Firestore service wrapper (CRUD for empires, stories)
3. GCS service wrapper (upload, presigned URLs)
4. Firebase auth verification middleware
5. Empire & story routers with pagination
6. Image proxy router
7. Health check + metrics

### Phase 2: AI Agents (Days 9-14)
1. DeepSeek client (async httpx wrapper)
2. LangGraph state definition (`StoryState` TypedDict)
3. Story Writer Node with structured output (Pydantic)
4. QA Nodes: historical, age-appropriate, coherence
5. QA Aggregator + Revision Loop logic
6. Image Prompt Generator Node
7. Image Prompt QA Node
8. Google Imagen 4 client (Vertex AI)
9. Publisher Node (Firestore + GCS)
10. LangGraph graph compilation + testing

### Phase 3: Frontend Shell (Days 15-19)
1. Next.js 15 App Router setup with Tailwind 4
2. shadcn/ui initialization (Button, Card, Dialog, Sheet, Tabs)
3. Firebase client auth (login, register, anonymous)
4. API client layer (`lib/api.ts`)
5. Navbar, Footer, layout shell
6. Empire grid page with filtering
7. Empire detail page with story list

### Phase 4: Story Reader (Days 20-24)
1. Page-flip animation component (Framer Motion)
2. Story page layout (text + image variants)
3. Progress tracking (localStorage + sync to backend)
4. Bookmarking
5. Text-to-speech toggle
6. Font size, dark/light mode
7. Mobile swipe navigation

### Phase 5: Generation & Seeding (Days 25-35)
1. Seed 60 empire records via script
2. Pilot batch: 3 empires × 5 stories
3. Manual QA spot-check, prompt refinement
4. Batch generation script with queue + backoff
5. Rolling generation (3-5 empires/week)
6. Monitor jobs, handle failures, retry logic
7. Generate cover images for empires

### Phase 6: Polish & Launch (Days 36-40)
1. Performance optimization (image lazy loading, ISR)
2. Accessibility audit (WCAG 2.1 AA)
3. SEO (meta tags, structured data for stories)
4. Analytics (Firebase Analytics + custom events)
5. Stress test with load
6. Deploy to Cloud Run + Vercel
7. Domain + SSL setup

---

## Testing Strategy

### Backend
- **Unit**: pytest for services, models, utility functions
- **Integration**: Testcontainers for Firestore emulator + GCS emulator
- **Agent**: Mock LLM responses for LangGraph node testing
- **Load**: Locust for API endpoint stress testing

### Frontend
- **Unit**: Vitest for component logic
- **Component**: Storybook for UI component isolation
- **E2E**: Playwright for critical user flows (browse → read → bookmark)
- **Visual**: Chromatic for UI regression (optional)

---

## Monitoring & Observability

- **Logging**: Structured JSON logs via `structlog` → Cloud Logging
- **Metrics**: Prometheus `/metrics` endpoint → Cloud Monitoring
- **Error Tracking**: Sentry integration (backend + frontend)
- **Uptime**: Cloud Run health checks + Uptime checks
- **Alerts**: Budget alerts (GCP), error rate alerts (Sentry), latency alerts (Cloud Monitoring)

---

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| DeepSeek API rate limits / downtime | High | Implement exponential backoff, queue system, fallback to OpenRouter |
| Imagen 4 content policy rejects | Medium | Pre-filter prompts with safety agent, keep backup generic prompts |
| Historical inaccuracy in AI stories | High | Strict Historical QA agent (≥0.85), manual spot-check pilot batch |
| Cost overruns | Medium | Budget alerts, usage quotas, optimize image resolution |
| Firestore read costs at scale | Medium | Cache hot data (empire lists) in Redis/Cloud Memorystore |
| Age-inappropriate content | High | Age-appropriateness QA agent (≥0.90), manual review for pilot |
| Large image storage costs | Low | Use WebP with PNG fallback, Cloud CDN caching |

---

## Appendix: 60 Indian Empires (Initial List)

**Ancient (c. 1500 BCE – 500 CE)**
1. Indus Valley Civilization
2. Mahajanapadas
3. Maurya Empire
4. Satavahana Dynasty
5. Kushan Empire
6. Gupta Empire
7. Western Kshatrapas
8. Pallava Dynasty
9. Chola Dynasty (Early)
10. Chera Dynasty

**Medieval (c. 500 – 1526 CE)**
11. Chalukya Dynasty
12. Rashtrakuta Dynasty
13. Pratihara Dynasty
14. Pala Empire
15. Sena Dynasty
16. Chola Empire (Imperial)
17. Pandya Dynasty
18. Hoysala Empire
19. Kakatiya Dynasty
20. Delhi Sultanate (Slave Dynasty)
21. Delhi Sultanate (Khilji)
22. Delhi Sultanate (Tughlaq)
23. Delhi Sultanate (Sayyid)
24. Delhi Sultanate (Lodi)
25. Vijayanagara Empire
26. Bahmani Sultanate
27. Bengal Sultanate
28. Jaunpur Sultanate
29. Malwa Sultanate
30. Gujarat Sultanate
31. Rajput Kingdoms (Mewar)
32. Rajput Kingdoms (Marwar)
33. Rajput Kingdoms (Amber/Jaipur)
34. Rajput Kingdoms (Bundi)
35. Ahom Kingdom
36. Gajapati Kingdom

**Early Modern (c. 1526 – 1857 CE)**
37. Mughal Empire (Babur)
38. Mughal Empire (Akbar)
39. Mughal Empire (Shah Jahan)
40. Mughal Empire (Aurangzeb)
41. Maratha Empire (Shivaji)
42. Maratha Empire (Peshwas)
43. Sikh Empire (Ranjit Singh)
44. Mysore Kingdom (Tipu Sultan)
45. Travancore Kingdom
46. Hyderabad State (Nizams)
47. Awadh State
48. Bengal Subah (Nawabs)
49. Carnatic Sultanate
50. Jodhpur State
51. Bikaner State
52. Kota State
53. Bundi State
54. Mewar (Post-Mughal)
55. Marwar (Post-Mughal)

**Regional / Others**
56. Chutiya Kingdom
57. Koch Kingdom
58. Dimasa Kingdom
59. Madurai Nayak Dynasty
60. Thanjavur Nayak Dynasty

*(This list is a starting point and can be refined.)*
