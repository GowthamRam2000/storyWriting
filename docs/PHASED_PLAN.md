# Indian Empires Story Book — Phased Implementation Plan

## Project Goal
Build an AI-powered story book web application featuring ~60 historical Indian empires, with 20 independent short stories per empire. Each story is 10 pages (~1,000 words/page), with Raja Ravi Varma-style portrait illustrations on pages 1, 4, and 7. Target audience: ages 8–16. All dependencies are latest stable as of 2026.

---

## Phase 0: Skeleton, Dependencies & Environment Setup

### 0.1 Project Scaffolding
1. Initialize monorepo root with `uv` workspace
2. Create directory structure:
   ```
   story/
   ├── backend/
   │   ├── app/
   │   │   ├── __init__.py
   │   │   ├── main.py
   │   │   ├── config.py
   │   │   ├── dependencies.py
   │   │   ├── routers/
   │   │   ├── services/
   │   │   ├── agents/
   │   │   ├── models/
   │   │   └── utils/
   │   ├── tests/
   │   ├── Dockerfile
   │   ├── docker-compose.yml
   │   ├── pyproject.toml
   │   └── .env.example
   ├── frontend/
   │   ├── app/
   │   ├── components/
   │   ├── lib/
   │   ├── public/
   │   ├── next.config.ts
   │   ├── tailwind.config.ts
   │   ├── tsconfig.json
   │   └── package.json
   ├── scripts/
   ├── docs/
   ├── .github/
   │   └── workflows/
   ├── pyproject.toml (root)
   └── README.md
   ```

### 0.2 Backend Dependencies (Python)
- `fastapi >= 0.115.0`
- `uvicorn[standard] >= 0.34.0`
- `pydantic >= 2.11.0`
- `pydantic-settings >= 2.8.0`
- `langgraph >= 0.3.0`
- `langchain-core >= 0.3.0`
- `httpx >= 0.28.0`
- `firebase-admin >= 6.7.0`
- `google-cloud-storage >= 3.0.0`
- `google-cloud-firestore >= 2.20.0`
- `structlog >= 25.1.0`
- `prometheus-client >= 0.21.0`
- `python-multipart >= 0.0.20`
- `tenacity >= 9.1.0`
- `python-dotenv >= 1.0.0`
- `email-validator >= 2.2.0`

Dev dependencies:
- `pytest >= 8.3.0`
- `pytest-asyncio >= 0.25.0`
- `pytest-cov >= 6.0.0`
- `ruff >= 0.9.0`
- `mypy >= 1.14.0`

### 0.3 Frontend Dependencies
- `next >= 15.0.0`
- `react >= 19.0.0`
- `react-dom >= 19.0.0`
- `typescript >= 5.7.0`
- `tailwindcss >= 4.0.0`
- `postcss >= 8.5.0`
- `@tailwindcss/postcss >= 4.0.0`
- `framer-motion >= 12.0.0`
- `firebase >= 11.0.0`
- `@radix-ui/react-*` (via shadcn/ui)
- `class-variance-authority >= 0.7.0`
- `clsx >= 2.1.0`
- `tailwind-merge >= 3.0.0`
- `lucide-react >= 0.500.0`
- `zustand >= 5.0.0` (state management)
- `react-hot-toast >= 2.5.0`

Dev dependencies:
- `@types/node >= 22.0.0`
- `@types/react >= 19.0.0`
- `@types/react-dom >= 19.0.0`
- `eslint >= 9.0.0`
- `eslint-config-next >= 15.0.0`
- `vitest >= 3.0.0`
- `@testing-library/react >= 16.0.0`
- `@testing-library/jest-dom >= 6.6.0`
- `jsdom >= 26.0.0`
- `playwright >= 1.50.0`

### 0.4 Environment Setup
1. **Create `.env.example`** with all required variables
2. **Firebase Project Setup**:
   - Create Firebase project in GCP Console
   - Enable Firestore Native mode
   - Create Cloud Storage bucket
   - Enable Firebase Authentication (Email/Password, Google OAuth, Anonymous)
   - Download Firebase Admin SDK service account JSON
3. **Vertex AI Setup**:
   - Enable Vertex AI API
   - Enable Imagen 4 model access
4. **DeepSeek / OpenRouter Setup**:
   - Create account, generate API key
5. **Ollama Cloud Setup**:
   - Create account, generate API key for QA agents
6. **Local Environment**:
   - Copy `.env.example` → `.env`
   - Place Firebase Admin SDK JSON in `backend/secrets/`
   - Verify all environment variables load correctly in FastAPI startup

### 0.5 Docker & Docker Compose
1. **Backend Dockerfile**:
   - Multi-stage build (builder + runtime)
   - Python 3.14 slim image
   - Non-root user
   - Health check endpoint
2. **docker-compose.yml**:
   - FastAPI service (port 8000)
   - Firestore emulator (for local dev)
   - Firebase Auth emulator (for local dev)
   - Volume mounts for secrets

### 0.6 CI/CD Scaffolding
1. **GitHub Actions workflows**:
   - `ci.yml`: Run ruff, mypy, pytest on PR
   - `deploy-backend.yml`: Build Docker, push to Artifact Registry, deploy to Cloud Run
   - `deploy-frontend.yml`: Build Next.js, deploy to Vercel
2. **Branch protection rules** (documented, not enforced yet)

### 0.7 Deliverables
- [ ] Monorepo structure committed
- [ ] Backend `uv sync` succeeds, `pytest --collect-only` runs
- [ ] Frontend `npm install` succeeds, `npm run build` succeeds (with placeholder pages)
- [ ] Docker Compose `up` starts backend + emulators
- [ ] `.env` loaded, config validated at startup
- [ ] All external service connections verified (Firebase, Vertex AI, DeepSeek, Ollama)

---

## Phase 1: Backend Implementation

### 1.1 Core Configuration & Dependencies
1. **`app/config.py`**: Pydantic Settings with all env vars
2. **`app/dependencies.py`**: FastAPI dependency injection container (FirestoreService, StorageService, etc.)
3. **`app/main.py`**: FastAPI app factory with:
   - CORS middleware
   - Structured logging (structlog)
   - Prometheus metrics endpoint `/metrics`
   - Health check `/health`
   - API versioning (`/api/v1/` prefix)
   - Exception handlers (HTTP 422, 500)

### 1.2 Data Models
1. **`app/models/empire.py`**: Empire Pydantic model with Firestore serialization
2. **`app/models/story.py`**: Story + QaReport models
3. **`app/models/page.py`**: Page model
4. **`app/models/user.py`**: UserProgress + UserNote models

### 1.3 Services Layer
1. **`app/services/firestore.py`**:
   - Empire CRUD + list with pagination
   - Story CRUD + list by empire + filter by age
   - User progress CRUD
2. **`app/services/storage.py`**:
   - Upload image to GCS
   - Generate presigned URLs
   - Delete/list images
3. **`app/services/auth_service.py`**:
   - Verify Firebase ID tokens
   - Extract user claims
   - Create/update user doc in Firestore

### 1.4 AI Clients
1. **`app/services/deepseek_client.py`**:
   - Async httpx wrapper for DeepSeek V4 Pro
   - Structured output (JSON mode) for story generation
   - Retry logic with tenacity
   - Cost tracking/logging
2. **`app/services/imagen_client.py`**:
   - Google Cloud Vertex AI client for Imagen 4
   - Generate images from prompts
   - Upload directly to GCS
   - Safety filtering handling

### 1.5 LangGraph Agent Pipeline
1. **`app/agents/state/story_state.py`**: TypedDict defining `StoryState` (draft, qa_reports, revision_count, image_prompts, image_urls, etc.)
2. **`app/agents/nodes/story_writer.py`**: Node calling DeepSeek V4 Pro to generate story with structured output
3. **`app/agents/nodes/historical_qa.py`**: Node reviewing historical accuracy
4. **`app/agents/nodes/age_appropriate_qa.py`**: Node reviewing age-appropriateness
5. **`app/agents/nodes/coherence_qa.py`**: Node reviewing narrative coherence
6. **`app/agents/nodes/qa_aggregator.py`**: Node aggregating scores, routing to revision or next stage
7. **`app/agents/nodes/image_prompt_gen.py`**: Node generating Imagen 4 prompts for pages 1, 4, 7
8. **`app/agents/nodes/image_prompt_qa.py`**: Node validating image prompts
9. **`app/agents/nodes/image_generator.py`**: Node calling Imagen 4 and uploading to GCS
10. **`app/agents/nodes/publisher.py`**: Node saving story to Firestore, updating empire count
11. **`app/agents/graph.py`**: LangGraph graph compilation:
    - Entry point: Story Writer
    - Parallel QA gate (historical + age + coherence)
    - Conditional edges: pass → image pipeline; fail → revision loop (max 3)
    - Image pipeline: prompt gen → prompt QA → image gen → publisher
    - End state: published / failed

### 1.6 API Routers
1. **`app/routers/health.py`**: `GET /health`, `GET /health/ready`
2. **`app/routers/auth.py`**: `POST /api/v1/auth/verify`
3. **`app/routers/empires.py`**:
   - `GET /api/v1/empires` (paginated list)
   - `GET /api/v1/empires/{empire_id}`
   - `GET /api/v1/empires/{empire_id}/stories`
4. **`app/routers/stories.py`**:
   - `GET /api/v1/stories/{story_id}`
   - `GET /api/v1/stories/{story_id}/pages/{page_num}`
5. **`app/routers/images.py`**: `GET /api/v1/images/{path}` (proxy/presigned)
6. **`app/routers/progress.py`** (authenticated):
   - `GET /api/v1/me/progress`
   - `POST /api/v1/me/progress`
   - `POST /api/v1/me/bookmarks`
   - `GET /api/v1/me/bookmarks`
7. **`app/routers/generation.py`** (admin, API key protected):
   - `POST /admin/generate/empire/{empire_id}`
   - `POST /admin/generate/batch`
   - `GET /admin/generate/status/{job_id}`
   - `GET /admin/qa/queue`
   - `POST /admin/qa/override`

### 1.7 Utility Modules
1. **`app/utils/prompts.py`**: All system prompts for agents (story writer, QA agents, image prompt generator)
2. **`app/utils/validators.py`**: Input validators
3. **`app/utils/logging_config.py`**: structlog configuration

### 1.8 Deliverables
- [ ] All routers return correct Pydantic models
- [ ] Firestore CRUD operations tested manually with emulator
- [ ] GCS upload/presigned URL tested manually
- [ ] LangGraph graph compiles and runs end-to-end with mocked LLM responses
- [ ] Backend starts successfully: `uvicorn app.main:app --reload`
- [ ] OpenAPI docs available at `/docs`

---

## Phase 2: Backend Testing

### 2.1 Unit Tests
1. **Model Tests**:
   - Empire serialization/deserialization round-trip
   - Story + Page + QaReport round-trip
   - UserProgress round-trip
   - Validation edge cases (empty lists, invalid ages)
2. **Service Tests**:
   - FirestoreService with mocked client
   - StorageService with mocked GCS bucket
   - AuthService with mocked Firebase token verification
3. **Client Tests**:
   - DeepSeekClient with `respx` mock server
   - ImagenClient with mock Vertex AI responses
4. **Config Tests**:
   - Settings load from `.env`
   - Missing required vars raise errors

### 2.2 Integration Tests
1. **Router Tests** (using `httpx.AsyncClient` + FastAPI `TestClient`):
   - `GET /health` returns 200
   - `GET /api/v1/empires` returns paginated list
   - `GET /api/v1/empires/{id}` returns 200 for existing, 404 for missing
   - `GET /api/v1/empires/{id}/stories` filters correctly
   - `GET /api/v1/stories/{id}` returns full story
   - `GET /api/v1/stories/{id}/pages/{num}` returns single page
   - Auth-protected endpoints reject missing/invalid tokens
   - Auth-protected endpoints accept valid Firebase tokens
2. **End-to-End Agent Tests**:
   - LangGraph graph executes full pipeline with mocked LLM
   - Revision loop triggers correctly on QA failure
   - Max revisions exceeded → story marked failed
   - Publisher node writes to Firestore + GCS mocks
3. **Error Handling**:
   - 422 on invalid Pydantic input
   - 500 with structured error JSON
   - Retry logic tested with simulated failures

### 2.3 Load Tests
1. **Locust configuration**:
   - Simulate 100 concurrent users
   - Empire list endpoint: target < 100ms p95
   - Story detail endpoint: target < 200ms p95
2. **Firebase emulator integration**:
   - Tests run against Firestore emulator
   - Data isolation between test runs

### 2.4 Code Quality
1. **Ruff**: Lint + format all Python files
2. **MyPy**: Type check with strict mode, zero errors
3. **Coverage**: >= 80% line coverage for services, >= 60% for routers

### 2.5 Deliverables
- [ ] `pytest` passes with > 50 tests
- [ ] Coverage report >= 70% overall
- [ ] `ruff check .` passes
- [ ] `mypy app/` passes with zero errors
- [ ] Load test results documented

---

## Phase 3: Frontend Implementation & Testing

### 3.1 Frontend Setup
1. **`npx create-next-app@latest`** with TypeScript, Tailwind, App Router
2. **`npx shadcn@latest init`** — initialize shadcn/ui with New York style
3. **Add shadcn components**: button, card, dialog, sheet, tabs, badge, avatar, skeleton, dropdown-menu, toggle, slider, progress, toast
4. **Install additional packages**: framer-motion, zustand, firebase, react-hot-toast
5. **Configure**:
   - `next.config.ts` with image domains (`storage.googleapis.com`)
   - `tailwind.config.ts` with custom colors (saffron, India green, navy)
   - `tsconfig.json` path aliases (`@/*`)

### 3.2 Core Layout & Components
1. **`app/layout.tsx`**:
   - Root layout with Noto Serif, Noto Sans, Kalam fonts
   - Theme provider (light/dark/parchment)
   - Toast provider
2. **`components/layout/Navbar.tsx`**:
   - Logo, search bar, age selector, auth state
   - Responsive mobile menu
3. **`components/layout/Footer.tsx`**:
   - Links, credits, decorative mandala SVG
4. **`components/ui/`**: shadcn base components + custom theme extensions

### 3.3 Pages
1. **`app/page.tsx` (Landing)**:
   - Hero with animated book opening (Framer Motion)
   - Featured empires carousel (auto-scroll, 6 empires)
   - Age selector pills (8-10, 11-13, 14-16)
   - Search bar with debounce
   - Genre filter chips
2. **`app/empires/page.tsx` (Empire Grid)**:
   - Filterable grid of `EmpireCard` components
   - Search by name, region, time period
   - Sort by name, story count
   - Pagination or infinite scroll
3. **`app/empire/[empireId]/page.tsx` (Empire Detail)**:
   - Header: cover image, name, time period, region, overview
   - Tabs: Overview | Stories | Timeline
   - Story list: `StoryCard` with title, teaser, read time, age badge, genre tags
   - CTA: "Start Reading" → first story
4. **`app/empire/[empireId]/story/[storyId]/page.tsx` (Story Reader)**:
   - **Page-flip animation** (CSS 3D transforms or Framer Motion)
   - Left/right arrow navigation (keyboard + click)
   - Swipe gesture on mobile (Framer Motion drag)
   - **Page layouts**:
     - Text pages: centered column, Noto Serif, 1.8 line-height, warm parchment bg
     - Image pages (1, 4, 7): full-bleed illustration with elegant text overlay or sidebar
   - Progress bar (linear, bottom)
   - Bookmark button (heart/star)
   - Text-to-speech toggle (Web Speech API)
   - Font size toggle (3 levels)
   - Theme toggle (parchment / white / dark)
5. **`app/(auth)/login/page.tsx`**:
   - Firebase Auth UI (email/password, Google OAuth)
   - Anonymous guest option
   - Redirect after login
6. **`app/(auth)/register/page.tsx`**:
   - Registration form with validation
   - Age input (8-16)

### 3.4 Empire Components
1. **`components/empire/EmpireCard.tsx`**:
   - Cover image, name, time period, region
   - Hover: overlay with overview preview
2. **`components/empire/EmpireGrid.tsx`**:
   - Responsive grid (1 col mobile → 4 col desktop)
   - Skeleton loading states
3. **`components/empire/EmpireFilter.tsx`**:
   - Region dropdown, time period slider, tag chips

### 3.5 Story Reader Components
1. **`components/story-reader/PageFlip.tsx`**:
   - 3D CSS transform for page flip
   - Framer Motion for smooth transitions
   - Preload next page content
2. **`components/story-reader/StoryPage.tsx`**:
   - Render text or image+text layout based on page number
   - Decorative border/frame for image pages
   - Page number indicator
3. **`components/story-reader/ProgressBar.tsx`**:
   - Linear progress with chapter/empire name
   - Click to jump to specific page
4. **`components/story-reader/ReaderControls.tsx`**:
   - Bookmark, TTS, font size, theme toggles
   - Share button

### 3.6 State Management & API
1. **`lib/firebase.ts`**: Firebase client initialization (auth + Firestore)
2. **`lib/api.ts`**: Typed API client (fetch/axios wrapper) for backend endpoints
3. **`stores/readerStore.ts`**: Zustand store for reader state (current page, settings, progress)
4. **`stores/authStore.ts`**: Zustand store for auth state (user, token, loading)

### 3.7 Frontend Unit Tests
1. **Component Tests** (Vitest + React Testing Library):
   - EmpireCard renders with correct props
   - StoryPage switches layout based on page number
   - ProgressBar calculates percentage correctly
   - ReaderControls toggle states correctly
2. **Store Tests** (Zustand):
   - Reader store updates page, persists settings
   - Auth store handles login/logout
3. **Utility Tests**:
   - API client parses responses correctly
   - Firebase auth helpers work

### 3.8 Frontend E2E Tests
1. **Playwright tests**:
   - Landing page loads, carousel visible
   - Navigate empire grid → detail → story reader
   - Page flip animation works
   - Bookmark persists after refresh
   - Auth flow: anonymous → signup → progress saved
2. **Visual Regression**:
   - Story reader screenshot comparison
   - Empire card hover state capture

### 3.9 Accessibility
1. WCAG 2.1 AA audit:
   - Semantic HTML (article, nav, main)
   - ARIA labels on interactive elements
   - Keyboard navigation (arrow keys, tab, enter)
   - Focus indicators
   - Color contrast ratios (text on parchment bg)
2. Lighthouse score target: >= 90 all categories

### 3.10 Deliverables
- [ ] All pages render correctly in dev (`npm run dev`)
- [ ] `npm run build` succeeds with zero errors
- [ ] `npm run test` (Vitest) passes with > 20 tests
- [ ] Playwright E2E tests pass (> 5 critical flows)
- [ ] Lighthouse score >= 90 on all categories
- [ ] Responsive design verified (mobile, tablet, desktop)

---

## Phase 4: Firebase Deployment & Production Setup

### 4.1 Firebase Project Configuration
1. **Firebase CLI**: Install globally, login with `firebase login`
2. **Initialize Firebase**:
   - `firebase init` → select Firestore, Hosting, Storage, Functions (optional)
   - Set default project
3. **Firestore Security Rules**:
   ```
   rules_version = '2';
   service cloud.firestore {
     match /databases/{database}/documents {
       match /empires/{empireId} {
         allow read: if request.auth != null || true;  // Public read
         allow write: if false;  // Backend only
       }
       match /stories/{storyId} {
         allow read: if request.auth != null || true;
         allow write: if false;
       }
       match /progress/{progressId} {
         allow read, write: if request.auth != null &&
           request.auth.uid == resource.data.user_id;
       }
       match /users/{userId} {
         allow read, write: if request.auth != null &&
           request.auth.uid == userId;
       }
     }
   }
   ```
4. **Cloud Storage Rules**:
   ```
   rules_version = '2';
   service firebase.storage {
     match /b/{bucket}/o {
       match /images/{allPaths=**} {
         allow read: if true;
         allow write: if false;  // Backend service account only
       }
     }
   }
   ```
5. **Firebase Authentication**:
   - Enable Email/Password provider
   - Enable Google provider (configure OAuth consent screen)
   - Enable Anonymous provider
   - Set authorized domains (localhost for dev, Vercel domain for prod)

### 4.2 Backend Deployment (Cloud Run)
1. **Docker Build**:
   ```bash
   docker build -t gcr.io/{PROJECT_ID}/story-backend:latest backend/
   docker push gcr.io/{PROJECT_ID}/story-backend:latest
   ```
2. **Deploy to Cloud Run**:
   ```bash
   gcloud run deploy story-backend \
     --image gcr.io/{PROJECT_ID}/story-backend:latest \
     --region us-central1 \
     --platform managed \
     --allow-unauthenticated \
     --set-.env-vars APP_ENV=production \
     --set-secrets FIREBASE_ADMIN_SDK_KEY_PATH=firebase-admin-sdk:latest
   ```
3. **Configure**:
   - Max instances: 100
   - CPU allocation: 1 vCPU
   - Memory: 2Gi
   - Timeout: 300s (for generation endpoints)
   - Concurrency: 80
4. **Domain Mapping** (optional):
   - Map custom domain to Cloud Run service
   - Configure SSL certificate

### 4.3 Frontend Deployment (Vercel)
1. **Vercel Project Setup**:
   - Import GitHub repo
   - Root directory: `frontend/`
   - Build command: `npm run build`
   - Output directory: `.next`
2. **Environment Variables** (Vercel dashboard):
   - `NEXT_PUBLIC_FIREBASE_API_KEY`
   - `NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN`
   - `NEXT_PUBLIC_FIREBASE_PROJECT_ID`
   - `NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET`
   - `NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID`
   - `NEXT_PUBLIC_FIREBASE_APP_ID`
   - `NEXT_PUBLIC_API_BASE_URL` (Cloud Run URL)
3. **Deploy**:
   ```bash
   cd frontend
   vercel --prod
   ```
4. **Configure**:
   - Enable ISR for empire/story pages
   - Image optimization domains whitelist
   - Edge function for auth middleware (optional)

### 4.4 Post-Deployment Verification
1. **Smoke Tests**:
   - Landing page loads (200, < 2s TTFB)
   - Empire grid API responds (< 500ms)
   - Story detail API responds (< 500ms)
   - Image URLs resolve correctly
2. **Auth Flow**:
   - Anonymous login works
   - Google OAuth redirect works
   - Email/password registration works
   - Protected endpoints require auth
3. **Generation Pipeline** (admin):
   - Trigger single empire generation
   - Monitor Firestore for job status updates
   - Verify images uploaded to GCS
4. **Monitoring Setup**:
   - Cloud Logging: structured logs from backend
   - Cloud Monitoring: CPU, memory, request latency alerts
   - Sentry: frontend + backend error tracking
   - Firebase Analytics: page views, user engagement

### 4.5 Backup & Disaster Recovery
1. **Firestore Scheduled Export**:
   - Daily export to `gs://storybook-backups/` bucket
   - 30-day retention
2. **GCS Object Versioning**:
   - Enable on `storybook-images` bucket
   - 30-day retention for overwritten images
3. **Cloud Run Revision Rollback**:
   - Keep last 3 revisions
   - Documented rollback procedure

### 4.6 Cost Monitoring
1. **GCP Budget Alerts**:
   - $50/month warning
   - $100/month alert
2. **Firebase Spark vs Blaze**:
   - Ensure Blaze plan for Cloud Functions / Firestore scaling
3. **Vercel Plan**:
   - Hobby plan for initial, upgrade to Pro if traffic > 100K requests/month

### 4.7 Deliverables
- [ ] Backend deployed to Cloud Run, `/health` returns 200
- [ ] Frontend deployed to Vercel, all pages render
- [ ] Firebase Auth working (all 3 providers)
- [ ] Firestore security rules deployed and tested
- [ ] GCS images publicly accessible via CDN
- [ ] Smoke tests pass from production URLs
- [ ] Monitoring dashboards accessible
- [ ] Rollback procedure documented
- [ ] Cost alerts configured

---

## Dependency Version Lock Summary

### Python (backend/pyproject.toml)
```
fastapi>=0.115.0
uvicorn[standard]>=0.34.0
pydantic>=2.11.0
pydantic-settings>=2.8.0
langgraph>=0.3.0
langchain-core>=0.3.0
httpx>=0.28.0
firebase-admin>=6.7.0
google-cloud-storage>=3.0.0
google-cloud-firestore>=2.20.0
structlog>=25.1.0
prometheus-client>=0.21.0
python-multipart>=0.0.20
tenacity>=9.1.0
python-dotenv>=1.0.0
email-validator>=2.2.0

[dev]
pytest>=8.3.0
pytest-asyncio>=0.25.0
pytest-cov>=6.0.0
ruff>=0.9.0
mypy>=1.14.0
types-python-dateutil>=2.9.0
```

### Node.js (frontend/package.json)
```
next: ^15.0.0
react: ^19.0.0
react-dom: ^19.0.0
typescript: ^5.7.0
tailwindcss: ^4.0.0
postcss: ^8.5.0
@tailwindcss/postcss: ^4.0.0
framer-motion: ^12.0.0
firebase: ^11.0.0
class-variance-authority: ^0.7.0
clsx: ^2.1.0
tailwind-merge: ^3.0.0
lucide-react: ^0.500.0
zustand: ^5.0.0
react-hot-toast: ^2.5.0

[dev]
@types/node: ^22.0.0
@types/react: ^19.0.0
@types/react-dom: ^19.0.0
eslint: ^9.0.0
eslint-config-next: ^15.0.0
vitest: ^3.0.0
@testing-library/react: ^16.0.0
@testing-library/jest-dom: ^6.6.0
jsdom: ^26.0.0
playwright: ^1.50.0
```

### Infrastructure
- **Python runtime**: 3.14+
- **Docker base image**: `python:3.14-slim`
- **Node runtime**: 22 LTS
- **Firebase Admin SDK**: 6.7.0+
- **Google Cloud SDK**: Latest (gcloud CLI)
- **Vercel CLI**: Latest

---

## Appendix: Environment Variables Checklist

```bash
# === Required for all environments ===
GCP_PROJECT_ID=
GCP_REGION=us-central1
FIRESTORE_DATABASE=(default)
GCS_BUCKET_NAME=

# Firebase Admin (backend)
FIREBASE_ADMIN_SDK_KEY_PATH=./secrets/firebase-admin-sdk.json

# DeepSeek / Story Generation
DEEPSEEK_API_KEY=
DEEPSEEK_BASE_URL=https://api.openrouter.ai/api/v1
DEEPSEEK_MODEL=deepseek/deepseek-v4-pro

# Google Imagen 4 / Image Generation
VERTEX_AI_PROJECT_ID=
VERTEX_AI_LOCATION=us-central1
VERTEX_IMAGEN_MODEL=imagen-4.0-generate-002

# QA Agents (Ollama Cloud)
OLLAMA_CLOUD_API_KEY=
OLLAMA_CLOUD_BASE_URL=https://api.ollama.cloud/v1
QA_AGENT_MODEL=qwen3:latest

# App Config
APP_ENV=development|production
APP_SECRET_KEY=                    # Min 32 chars for production
API_RATE_LIMIT=100/minute
LOG_LEVEL=INFO

# === Frontend only (..env.local) ===
NEXT_PUBLIC_FIREBASE_API_KEY=
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=
NEXT_PUBLIC_FIREBASE_PROJECT_ID=
NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=
NEXT_PUBLIC_FIREBASE_APP_ID=
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
```
