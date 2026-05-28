# 🛍️ Shopify Liquid Generator — Complete Project Task & Feature Specification
### Version 2.0 | Full Build Reference

> This document is the single source of truth for every feature, task, subtask, and implementation detail required to build this project end-to-end. It is organized by domain — Frontend, Backend, AI Pipeline, RAG/Vector, Database, Cost Tracking, Infrastructure, Testing, and Quality. Every item is written to be directly actionable.

---

## 📋 Table of Contents

1. [Project Setup & Infrastructure](#1-project-setup--infrastructure)
2. [Frontend — IDE Shell & Layout](#2-frontend--ide-shell--layout)
3. [Frontend — Left Panel: Agent Chat](#3-frontend--left-panel-agent-chat)
4. [Frontend — Center Panel: File Explorer + Code Editor](#4-frontend--center-panel-file-explorer--code-editor)
5. [Frontend — Right Panel: Live Preview](#5-frontend--right-panel-live-preview)
6. [Frontend — Global State & Hooks](#6-frontend--global-state--hooks)
7. [Frontend — Cost Tracker UI](#7-frontend--cost-tracker-ui)
8. [Backend — Project Setup & Core](#8-backend--project-setup--core)
9. [Backend — Generation Pipeline (POST /generate)](#9-backend--generation-pipeline-post-generate)
10. [Backend — Save to Model (POST /save-to-model)](#10-backend--save-to-model-post-save-to-model)
11. [Backend — External Upload (POST /upload)](#11-backend--external-upload-post-upload)
12. [Backend — Jobs & History APIs](#12-backend--jobs--history-apis)
13. [Backend — Cost APIs](#13-backend--cost-apis)
14. [Backend — WebSocket (Real-time Progress)](#14-backend--websocket-real-time-progress)
15. [Backend — Shared Services](#15-backend--shared-services)
16. [AI Pipeline — Image Description (GPT-4o Vision)](#16-ai-pipeline--image-description-gpt-4o-vision)
17. [AI Pipeline — Code Generation (Claude)](#17-ai-pipeline--code-generation-claude)
18. [AI Pipeline — System Prompt Engineering](#18-ai-pipeline--system-prompt-engineering)
19. [RAG / Vector Layer — Embedding & Retrieval](#19-rag--vector-layer--embedding--retrieval)
20. [RAG / Vector Layer — Diff & Learning Loop](#20-rag--vector-layer--diff--learning-loop)
21. [Database — PostgreSQL Schema & Migrations](#21-database--postgresql-schema--migrations)
22. [Database — File Storage (S3 / R2)](#22-database--file-storage-s3--r2)
23. [Cost Tracking — Full Implementation](#23-cost-tracking--full-implementation)
24. [Testing](#24-testing)
25. [DevOps & Deployment](#25-devops--deployment)
26. [Engineering Rules & Non-Negotiables](#26-engineering-rules--non-negotiables)
27. [Master Task Checklist](#27-master-task-checklist)

---

## 1. Project Setup & Infrastructure

### 1.1 Repository Structure
- [ ] Create monorepo with two root folders: `backend/` and `frontend/`
- [ ] Add root-level `.env.example` with all required keys documented
- [ ] Add root-level `README.md`, `ARCHITECTURE.md`, `TASKS.md` (this file)
- [ ] Add `.gitignore` covering Python venvs, `node_modules`, `.env`, `__pycache__`, `.zip` test files
- [ ] Set up Git with a `main` branch (production) and `dev` branch (active development)

### 1.2 Backend Environment
- [ ] Python 3.11+ environment via `venv` or `pyenv`
- [ ] `requirements.txt` pinning all dependencies with exact versions
- [ ] `config.py` — loads all env vars using `pydantic-settings`, raises on missing required keys at startup
- [ ] Confirm FastAPI runs at `http://localhost:8000`
- [ ] Confirm `/docs` Swagger UI is accessible in development

### 1.3 Frontend Environment
- [ ] Next.js 14+ with TypeScript, App Router
- [ ] Tailwind CSS configured
- [ ] Monaco Editor package installed (`@monaco-editor/react`)
- [ ] LiquidJS installed (`liquidjs`)
- [ ] Confirm dev server runs at `http://localhost:3000`
- [ ] ESLint + Prettier configured with a shared config

### 1.4 Environment Variables — Full List

All variables must exist in `.env.example` with comments:

```
# AI APIs
OPENAI_API_KEY              # GPT-4o Vision + Embeddings
ANTHROPIC_API_KEY           # Claude code generation

# Vector DB
PINECONE_API_KEY
PINECONE_ENV
PINECONE_INDEX_NAME         # e.g. liquid-improvements

# File Storage
S3_BUCKET_NAME
S3_REGION
AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY

# Database
DATABASE_URL                # postgresql://...

# Application
SECRET_KEY
MAX_FILE_SIZE_MB            # default: 10
SYSTEM_PROMPT_VERSION       # must match filename in prompts/
CORS_ORIGINS                # comma-separated

# Cost Tracking
ENABLE_COST_TRACKING        # true / false
MAX_COST_PER_JOB_USD        # optional abort threshold
COST_ALERT_THRESHOLD_USD    # optional all-time alert

# Frontend
NEXT_PUBLIC_API_BASE_URL
NEXT_PUBLIC_WS_BASE_URL
```

---

## 2. Frontend — IDE Shell & Layout

### 2.1 Root Page Layout
- [ ] Build full-viewport single-page layout — no scrolling at root level
- [ ] Three-panel horizontal split: Left (Agent Chat) | Center (Editor) | Right (Preview)
- [ ] Panels are **resizable** via drag handles between each panel
- [ ] Minimum panel widths enforced: Left 280px, Center 400px, Right 320px
- [ ] Global top bar spanning all three panels containing:
  - App logo / name "🛍️ Shopify Liquid Generator"
  - Active job name/tag display — `[Job: hero-section-001]`
  - Live cost badge — `[$0.24]` — updates during generation
  - New Job button
  - Settings icon (links to cost dashboard + env info)

### 2.2 Panel Resize System
- [ ] Implement drag-to-resize between Left↔Center and Center↔Right
- [ ] Persist panel widths to `localStorage` so they survive page refresh
- [ ] Panels collapse to icon-only mode when dragged below minimum width
- [ ] Keyboard shortcut to reset panels to default proportions (e.g. 25% / 45% / 30%)

### 2.3 Global UI Standards
- [ ] Dark theme as default (VS Code-inspired: dark background, syntax-color accents)
- [ ] Light theme option via toggle in settings
- [ ] All interactive elements have hover and focus states
- [ ] Loading states on all async operations — never a frozen UI
- [ ] Error states for all API failures — displayed inline, not as alerts/popups
- [ ] Responsive behavior: on screens below 900px wide, collapse to a tab-based layout (Chat | Editor | Preview tabs)

---

## 3. Frontend — Left Panel: Agent Chat

### 3.1 Conversation Thread
- [ ] Render a scrollable chat thread of alternating agent and user message bubbles
- [ ] Agent bubbles: left-aligned, distinct background (e.g. dark blue or dark gray)
- [ ] User bubbles: right-aligned, accent color background
- [ ] Each message displays a timestamp
- [ ] Image upload messages render a thumbnail of the uploaded image inside the bubble
- [ ] Thread auto-scrolls to bottom on each new message
- [ ] Thread is fully scrollable upward to see full conversation history

### 3.2 Agent State Machine (implement in `useAgentState.ts`)

The agent must pass through these states in sequence. Each state controls what UI is shown and what the agent says.

| State | Agent Message | UI Shown |
|-------|--------------|----------|
| `IDLE` | "Hi! I'm your Shopify Liquid Generator. To get started, please upload a screenshot of the UI section you'd like me to build." | Welcome + Component Upload Zone |
| `WAITING_FOR_COMPONENT_IMAGE` | Upload zone active, awaiting image | Component Image Upload Zone (active) |
| `WAITING_FOR_SECTION_IMAGE` | "Thanks! I can see this is a [detected type] component. To understand the full layout width and spacing context, could you also upload a screenshot of the entire section this component lives in?" + Skip button | Section Image Upload Zone + Skip button |
| `WAITING_FOR_PROMPT` | "Great! Now describe any specific requirements — color scheme, admin settings, animations, brand guidelines." | Text input bar (active) |
| `GENERATING` | "Generating your Shopify section now..." + progress bar + live cost ticker | Progress bar, step labels, cost ticker |
| `REVIEW_MODE` | "Here are your generated files. Edit them in the code editor, preview changes live, and click Save to Model when you're happy." | No special UI — editor and preview are now active |
| `REGENERATING` | "Re-running with your updated instructions..." | Same as GENERATING |

- [ ] State transitions are only triggered by the correct user action (not skippable except where "Skip" is shown)
- [ ] `REVIEW_MODE` persists until user starts a new job or re-prompts
- [ ] Re-prompting in `REVIEW_MODE` text bar transitions to `REGENERATING`
- [ ] State is stored in `useAgentState` hook and shared via context

### 3.3 Component Image Upload Zone
- [ ] Drag-and-drop zone activated when agent is in `WAITING_FOR_COMPONENT_IMAGE` state
- [ ] Also accepts click-to-browse file picker
- [ ] Accepted formats: PNG, JPG, WEBP
- [ ] Max file size: `MAX_FILE_SIZE_MB` from env (default 10MB)
- [ ] On upload: show thumbnail preview in chat bubble, transition agent state
- [ ] Reject invalid formats with inline error message inside the chat
- [ ] File validation: check MIME type, not just extension

### 3.4 Full-Section Image Upload Zone
- [ ] Shown after component image is accepted (state: `WAITING_FOR_SECTION_IMAGE`)
- [ ] Same drag-and-drop + click behavior as component image
- [ ] **Skip button** visible alongside the upload zone — if clicked, transitions to `WAITING_FOR_PROMPT` without a section image
- [ ] Show explanatory note below the upload zone: *"This helps determine the full layout width, column count, and container constraints — strongly recommended for hero, banner, and grid sections."*
- [ ] On upload: thumbnail shown in chat bubble, agent transitions to `WAITING_FOR_PROMPT`

### 3.5 Text Input Bar
- [ ] Single-line input at the bottom of the left panel (expands to multiline on Shift+Enter)
- [ ] Visible and active during `WAITING_FOR_PROMPT` and `REVIEW_MODE` states
- [ ] Placeholder text changes based on state:
  - `WAITING_FOR_PROMPT`: "Describe your requirements (color, layout, settings…)"
  - `REVIEW_MODE`: "Ask me to adjust, regenerate, or fix something…"
- [ ] Submit on Enter key (not Shift+Enter — that adds a newline)
- [ ] Submit button alongside input
- [ ] Disabled with a spinner during `GENERATING` and `REGENERATING` states

### 3.6 Generation Progress Bar
- [ ] Shown during `GENERATING` and `REGENERATING` states
- [ ] Driven by WebSocket events — each step completion updates the bar
- [ ] Shows current step label: "Analyzing image…", "Fetching context…", "Generating code…", "Packaging files…"
- [ ] Progress percentages: image_desc=25%, vector_fetch=40%, code_gen=85%, complete=100%
- [ ] Animated fill (CSS transition on width)
- [ ] On `complete` event: bar shows 100%, then fades out after 1.5 seconds

### 3.7 Live Cost Ticker
- [ ] Displayed below the progress bar during generation
- [ ] Updated by WebSocket `cost_so_far` field in each step event
- [ ] Format: `💰 $0.013` — animates incrementally as cost grows
- [ ] After generation: shows final cost with breakdown tooltip on hover (each step's cost)
- [ ] Remains visible in `REVIEW_MODE` as a static total

### 3.8 Job History Sidebar
- [ ] Collapsible panel accessible via a History icon at the top of the left panel
- [ ] Shows a list of all past jobs fetched from `GET /jobs`
- [ ] Each history row displays:
  - Job tag / name (e.g. "hero-section")
  - Status badge: `done` (green), `failed` (red), `processing` (yellow pulse)
  - Cost badge: "$0.24"
  - Date: relative time (e.g. "2 hours ago")
  - Download button: downloads model ZIP
  - Re-open button: loads job files back into editor and preview
- [ ] Clicking a history item loads that job into `REVIEW_MODE` without re-generating
- [ ] History list is paginated or virtualized if more than 20 items

---

## 4. Frontend — Center Panel: File Explorer + Code Editor

### 4.1 File Explorer (Tree)
- [ ] Rendered as a collapsible tree in the top ~30% of the center panel
- [ ] Populated from `files` object in the WebSocket `complete` event (or from `GET /jobs/{id}/files`)
- [ ] Tree structure reflects the ZIP directory layout:
  ```
  sections/
    └ {name}.liquid
  assets/
    ├ {name}.css
    └ {name}.js     (only if present)
  schema/
    └ {name}.json   (only if present)
  meta/
    ├ tags.json
    └ description.md
  ```
- [ ] Folders are collapsible/expandable with a chevron icon
- [ ] Clicking a file opens it as a new tab in the editor
- [ ] File icons: Liquid (orange), CSS (blue), JS (yellow), JSON (gray), MD (white)
- [ ] Modified files show a dot indicator in the tree (same as the tab indicator)
- [ ] Empty state: "No files yet — generate a section to see files here"

### 4.2 File Tabs
- [ ] Tab bar sits between the file tree and the Monaco editor
- [ ] Multiple files can be open simultaneously as tabs
- [ ] Active tab is highlighted
- [ ] Unsaved (locally modified) tab shows a dot `●` indicator on the tab
- [ ] Tabs can be closed via an `×` button — prompts "Unsaved changes will be lost" if tab has unsaved edits
- [ ] Keyboard shortcut: Ctrl+W / Cmd+W to close active tab
- [ ] Keyboard shortcut: Ctrl+Tab to cycle through open tabs

### 4.3 Monaco Code Editor
- [ ] Integrate `@monaco-editor/react`
- [ ] Language auto-detected from file extension:
  - `.liquid` → `liquid` (or `html` as fallback since Monaco doesn't natively support Liquid)
  - `.css` → `css`
  - `.js` → `javascript`
  - `.json` → `json`
  - `.md` → `markdown`
- [ ] Register a custom Liquid language definition in Monaco for syntax highlighting of `{% %}` and `{{ }}` tags
- [ ] Editor theme matches the global app theme (dark/light)
- [ ] Editor options:
  - `fontSize: 13`
  - `wordWrap: "on"`
  - `minimap: { enabled: true }`
  - `scrollBeyondLastLine: false`
  - `tabSize: 2`
  - `formatOnPaste: true`
- [ ] **Ctrl+S / Cmd+S** keyboard shortcut: saves the current file to component state and triggers a preview refresh
- [ ] On save: set unsaved indicator to false for that file's tab and tree node
- [ ] Changes to the editor update a local `editedFiles` map in state: `{ filename: latestContent }`

### 4.4 Inline Schema Validation
- [ ] On `.json` files: parse JSON on every keystroke (debounced 500ms)
- [ ] If JSON is invalid: show a red squiggly underline at the invalid line in Monaco
- [ ] If JSON is valid Shopify schema: validate required fields (`name`, `settings`, `blocks` if present)
- [ ] Show Monaco diagnostic markers for schema violations (e.g. unknown setting type)

---

## 5. Frontend — Right Panel: Live Preview

### 5.1 Preview iframe
- [ ] Sandboxed `<iframe>` with `sandbox="allow-scripts"` attribute
- [ ] On generation complete (or on file save), rebuild the preview HTML and load it into the iframe via `srcdoc`
- [ ] Preview HTML structure:
  ```html
  <!DOCTYPE html>
  <html>
  <head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>/* inject .css file content here */</style>
  </head>
  <body>
    <!-- inject rendered Liquid HTML here (via LiquidJS) -->
    <script>/* inject .js file content here */</script>
  </body>
  </html>
  ```
- [ ] Liquid template rendered client-side using `liquidjs` with mock context (see section 5.3)
- [ ] On render error (Liquid parse fail, JS error): show a red error banner inside the preview panel with the error message, do NOT crash the app
- [ ] Preview updates automatically on every Ctrl+S in the editor
- [ ] Manual Refresh button also available

### 5.2 Viewport Switcher
- [ ] Three buttons: `[📱 Mobile]` `[📟 Tablet]` `[🖥 Desktop]`
- [ ] Mobile: iframe width = 375px, centered in panel
- [ ] Tablet: iframe width = 768px, centered in panel (scrollable if panel is narrower)
- [ ] Desktop: iframe width = 100% of panel (up to 1280px)
- [ ] Active viewport button is highlighted
- [ ] Switching viewport does NOT re-render content — only changes the iframe width

### 5.3 Mock Shopify Context Builder (`MockContextBuilder.ts`)
- [ ] Reads the active `schema.json` file from editor state
- [ ] Parses all `settings` in the schema
- [ ] Maps each setting `type` to a sensible mock value:

| Setting Type | Mock Value |
|-------------|-----------|
| `text` | `"Sample heading text"` |
| `textarea` | `"Sample longer paragraph content for this section."` |
| `richtext` | `"<p>Sample paragraph</p>"` |
| `image_picker` | `"https://placehold.co/800x400?text=Image"` |
| `color` | `"#1a1a1a"` |
| `range` | midpoint of `min` and `max` values |
| `checkbox` | `true` |
| `select` | first `options[0].value` |
| `radio` | first `options[0].value` |
| `url` | `"#"` |
| `video` | `null` |
| `font_picker` | `"Helvetica Neue, sans-serif"` |
| `number` | `10` |

- [ ] Build a `section.settings` object from the mapped values
- [ ] Pass it to LiquidJS as `{ section: { settings: mappedValues } }`
- [ ] If no schema.json exists, use an empty `section.settings` object
- [ ] Re-run on every schema.json save

### 5.4 Save to Model Button
- [ ] Large, prominent button in the right panel below the preview
- [ ] Label: `💾 Save to Model`
- [ ] Visible only in `REVIEW_MODE` (hidden during generation, hidden when no job is loaded)
- [ ] On click:
  1. Collect all files from `editedFiles` state (including unmodified files from original generation)
  2. Call `POST /jobs/{job_id}/save-to-model` with `{ edited_files }`
  3. Show loading spinner on button during request
  4. On success: show green checkmark + "Saved! This will improve future generations." for 3 seconds, then revert to normal button state
  5. On failure: show red error text below the button
- [ ] Button is disabled if no edits have been made (no files in `editedFiles` differ from original)

### 5.5 Cost Summary Panel
- [ ] Displayed below the Save to Model button in the right panel
- [ ] Shows:
  - Total cost: `$0.24`
  - Total tokens: `7,412`
- [ ] Clicking expands a step-by-step breakdown:
  - image_desc: model, input tokens, output tokens, cost
  - vector_fetch: model, input tokens, cost
  - code_gen: model, input tokens, output tokens, cost
- [ ] Data fetched from `GET /jobs/{job_id}/cost`

---

## 6. Frontend — Global State & Hooks

### 6.1 `useAgentState.ts`
- [ ] Manages the agent conversation state machine
- [ ] Exposes: `{ state, messages, transitionTo, addMessage }`
- [ ] `addMessage(role, content, type)` — adds a message to the conversation thread
- [ ] `transitionTo(newState)` — validates transition is legal, updates state, triggers agent message for new state
- [ ] Persists conversation history in component state (not localStorage — a page refresh starts a new job)

### 6.2 `useWebSocket.ts`
- [ ] Opens a WebSocket connection to `WS /ws/jobs/{job_id}/progress` when a job starts
- [ ] Handles incoming message types:
  - `step_done` → update progress bar + cost ticker
  - `complete` → receive file contents, transition agent to `REVIEW_MODE`, close WS
  - `error` → display error in chat, close WS
- [ ] Auto-closes connection on component unmount
- [ ] Reconnect logic: if connection drops during generation, retry up to 3 times with 2-second delay
- [ ] Exposes: `{ progress, costSoFar, isConnected, files }`

### 6.3 `useJobFiles.ts`
- [ ] Manages the `editedFiles` map: `{ filename: content }`
- [ ] Initially populated from the WebSocket `complete` event (original generated files)
- [ ] Updated on every Ctrl+S in the editor
- [ ] Tracks which files have been modified: `{ filename: boolean }`
- [ ] Exposes: `{ files, editedFiles, modifiedFiles, updateFile, hasUnsavedEdits }`
- [ ] `hasUnsavedEdits` compares `editedFiles` against original `files` to power the Save to Model button disabled state

### 6.4 API Client (`lib/api.ts`)
- [ ] All REST calls go through this module — no direct fetch calls in components
- [ ] Functions:
  - `generateSection(formData: FormData)` → `POST /generate`
  - `getJobs()` → `GET /jobs`
  - `getJobFiles(jobId)` → `GET /jobs/{id}/files`
  - `getJobCost(jobId)` → `GET /jobs/{id}/cost`
  - `saveToModel(jobId, editedFiles)` → `POST /jobs/{id}/save-to-model`
  - `uploadZip(jobId, file)` → `POST /jobs/{id}/upload`
  - `downloadModelZip(jobId)` → `GET /jobs/{id}/download/model`
  - `deleteJob(jobId)` → `DELETE /jobs/{id}`
  - `getCostSummary()` → `GET /cost/summary`
- [ ] All functions return typed responses using TypeScript interfaces from `types/index.ts`
- [ ] All functions handle HTTP errors and throw typed `ApiError` objects
- [ ] Base URL from `NEXT_PUBLIC_API_BASE_URL`

### 6.5 TypeScript Types (`types/index.ts`)
Define and export all shared types:

```typescript
type AgentState = 'IDLE' | 'WAITING_FOR_COMPONENT_IMAGE' | 'WAITING_FOR_SECTION_IMAGE' | 'WAITING_FOR_PROMPT' | 'GENERATING' | 'REVIEW_MODE' | 'REGENERATING'

type JobStatus = 'pending' | 'processing' | 'done' | 'failed'

interface Job {
  job_id: string
  tags: string[]
  description: string
  status: JobStatus
  total_cost_usd: number
  total_tokens: number
  created_at: string
}

interface GeneratedFiles {
  [filename: string]: string
}

interface CostStep {
  step: string
  model: string
  input_tokens: number
  output_tokens: number
  cost_usd: number
}

interface JobCost {
  job_id: string
  total_cost_usd: number
  total_tokens: number
  steps: CostStep[]
}

interface WsProgressEvent {
  step: string
  status: 'done' | 'in_progress' | 'complete' | 'error'
  cost_so_far?: number
  files?: GeneratedFiles
  total_cost?: number
  message?: string
}
```

---

## 7. Frontend — Cost Tracker UI

### 7.1 `LiveCostTicker.tsx`
- [ ] Displays during `GENERATING` state only
- [ ] Shows running total: `💰 $0.024`
- [ ] Updates on each WebSocket `cost_so_far` push
- [ ] Smooth number animation (count-up effect) on each update
- [ ] After generation: transitions to static display, no animation

### 7.2 `CostBadge.tsx`
- [ ] Small inline badge displaying a job's total cost
- [ ] Used in: top bar (current job), Job History rows
- [ ] Formats: `$0.24` for amounts ≥ $0.01, `<$0.01` for very small amounts
- [ ] Color: green for < $0.10, yellow for $0.10–$0.50, red for > $0.50

### 7.3 `CostDashboard.tsx`
- [ ] Accessible via Settings icon in the top bar
- [ ] Opens as a modal or slide-out panel
- [ ] Fetches data from `GET /cost/summary`
- [ ] Displays:
  - Total all-time spend: `$12.47`
  - Total jobs run: `52`
  - Average cost per job: `$0.24`
  - Total tokens consumed: `387,120`
  - Provider breakdown table:
    | Provider | Input Tokens | Output Tokens | Total Cost |
    |---------|-------------|--------------|-----------|
    | GPT-4o | 142,100 | 26,640 | $4.22 |
    | Claude Sonnet | 98,200 | 13,490 | $4.97 |
    | Embeddings | 210,820 | 0 | $0.004 |
  - Per-job history table: same as Job History but includes a "Cost" column and expandable step breakdown on row click

---

## 8. Backend — Project Setup & Core

### 8.1 FastAPI App Structure
- [ ] `main.py` — creates the FastAPI app, registers all routers, sets up CORS, starts WebSocket manager
- [ ] `config.py` — `pydantic-settings` class loading all env vars, validates on startup
- [ ] `db.py` — async SQLAlchemy engine + session factory using `asyncpg` driver
- [ ] All route files in `routes/` — no business logic in routes, only service calls
- [ ] All business logic in `services/`
- [ ] All SQLAlchemy ORM models in `models/`
- [ ] All Pydantic schemas (request/response bodies) in `models/schemas.py`

### 8.2 CORS Configuration
- [ ] Allow origins from `CORS_ORIGINS` env var (comma-separated)
- [ ] Allow methods: GET, POST, DELETE, OPTIONS
- [ ] Allow headers: Content-Type, Authorization
- [ ] Allow credentials: True

### 8.3 Error Handling
- [ ] Global exception handler returning `{ "error": "InternalServerError", "detail": "..." }`
- [ ] Validation errors (Pydantic) return 422 with field-level error detail
- [ ] File too large returns 413 with message
- [ ] Job not found returns 404 with `job_id` in response
- [ ] All error responses have consistent structure: `{ "error": string, "detail": string, "job_id"?: string }`

### 8.4 File Upload Validation
- [ ] Validate MIME type of uploaded files (not just extension)
- [ ] Accepted image MIME types: `image/png`, `image/jpeg`, `image/webp`
- [ ] Accepted ZIP MIME type: `application/zip`, `application/octet-stream`
- [ ] Reject files above `MAX_FILE_SIZE_MB`
- [ ] Return 415 Unsupported Media Type for invalid MIME types

---

## 9. Backend — Generation Pipeline (POST /generate)

**File:** `routes/generate.py` + `services/image_description.py` + `services/code_generation.py` + `services/zip_handler.py`

### 9.1 Route Handler (`POST /generate`)
- [ ] Accept: `multipart/form-data` with fields:
  - `component_image`: required, image file
  - `section_image`: optional, image file
  - `user_prompt`: required, string
- [ ] Assign `job_id = uuid4()`
- [ ] Write initial `jobs` row with `status = "processing"`
- [ ] Start pipeline as a **background task** (FastAPI `BackgroundTasks`)
- [ ] Return immediately: `{ "job_id": job_id, "status": "processing" }`
- [ ] Pipeline runs async in background and streams progress via WebSocket

### 9.2 Step 1 — Image Description (`image_description.py`)
- [ ] Accept: component_image bytes + optional section_image bytes
- [ ] Build OpenAI messages array:
  - System: instruction to describe the UI layout in structured markdown
  - User: image content block(s) + text instruction
- [ ] If section_image is provided: include both images in the same request with labels ("This is the component:" and "This is the full section context:")
- [ ] Call `openai.chat.completions.create(model="gpt-4o", messages=..., max_tokens=2000)`
- [ ] Return the text content as `image_description.md`
- [ ] On API error: raise `PipelineStepError("image_desc")` — caught by pipeline runner, sets job status to `failed`
- [ ] Log cost immediately after API response (see section 23)

### 9.3 Step 2 — Vector Context Fetch (`vector_service.py`)
- [ ] Generate a short query string from the image description summary + user prompt
- [ ] Embed the query string using `text-embedding-3-small`
- [ ] Query Vector DB with the embedding, filtering by tags that match current job
- [ ] Retrieve top-3 results
- [ ] Format results as a plain-text context string for injection into the Claude prompt:
  ```
  Based on past human corrections for similar sections:
  - [improvement_notes from result 1]
  - [improvement_notes from result 2]
  - [improvement_notes from result 3]
  ```
- [ ] If no results found: return an empty string (don't fail, just skip context)
- [ ] Log embedding cost immediately

### 9.4 Step 3 — Code Generation (`code_generation.py`)
- [ ] Load system prompt from `prompts/shopify-liquid-master-prompt-v1_4.md` at service init (cache in memory, reload on SYSTEM_PROMPT_VERSION change)
- [ ] Build the full prompt:
  ```
  [system_prompt]

  --- IMAGE DESCRIPTION ---
  {image_description}

  --- FULL SECTION CONTEXT ---
  {section_image_description if provided, else "Not provided"}

  --- USER INSTRUCTIONS ---
  {user_prompt}

  --- PAST CORRECTIONS (from similar sections) ---
  {vector_context if non-empty, else "No prior corrections available."}
  ```
- [ ] Call `anthropic.messages.create(model="claude-sonnet-4-20250514", max_tokens=8000, system=system_prompt, messages=[...])`
- [ ] Parse Claude's response: extract each file by its filename delimiter
- [ ] Expected output format from Claude (enforce via system prompt):
  ```
  === FILE: sections/section-name.liquid ===
  [liquid code]

  === FILE: assets/section-name.css ===
  [css code]

  === FILE: schema/section-name.json ===
  [json code]
  ```
- [ ] Return a dict: `{ "sections/name.liquid": "...", "assets/name.css": "...", ... }`
- [ ] If Claude fails to produce a file: log warning, continue with remaining files (don't fail entire job)
- [ ] Log generation cost immediately

### 9.5 Step 4 — ZIP Handler (`zip_handler.py`)
- [ ] Accept: `files: dict[str, str]` (filename → content)
- [ ] Create in-memory ZIP using Python `zipfile.ZipFile(io.BytesIO(), "w")`
- [ ] Write each file at its correct path inside the ZIP
- [ ] Also write `/meta/tags.json` and `/meta/description.md` (generated from image description)
- [ ] Return the ZIP as bytes

### 9.6 Step 5 — DB Writes (parallel where possible)
- [ ] Upload `component_image` to S3 at key `jobs/{job_id}/component_image.{ext}`
- [ ] Upload `section_image` to S3 at key `jobs/{job_id}/section_image.{ext}` (if provided)
- [ ] Upload `model_zip` to S3 at key `jobs/{job_id}/model_zip.zip` — **mark this as IMMUTABLE in code comments and in the S3 object tag `immutable=true`**
- [ ] Write all `cost_log` rows to PostgreSQL (one per API call made)
- [ ] Update `jobs` row: `status = "done"`, `total_cost_usd`, `total_tokens`, `tags`, `description`
- [ ] All writes happen in parallel using `asyncio.gather()` where possible

### 9.7 Pipeline Runner (orchestrator in `generate.py`)
- [ ] Wraps all 5 steps in a try/except
- [ ] On any step failure: update `jobs.status = "failed"`, emit WebSocket error event, return
- [ ] Emits a WebSocket event after each step completes (see section 14)
- [ ] Cost guard: if `MAX_COST_PER_JOB_USD` is set and estimated cost exceeds it mid-pipeline, abort and return a cost-exceeded error

---

## 10. Backend — Save to Model (POST /save-to-model)

**File:** `routes/save_to_model.py` + `services/diff_service.py` + `services/vector_service.py`

### 10.1 Route Handler
- [ ] Accept: `{ "edited_files": { "filename": "content" } }` as JSON body
- [ ] Validate `job_id` exists and has `status = "done"`
- [ ] Call `diff_service.compute_diff(job_id, edited_files)`
- [ ] Embed diff → Vector DB
- [ ] Save `edited_files` as `user_zip` to S3
- [ ] Return: `{ "status": "saved", "improvement_summary": "...", "files_changed": [...] }`

### 10.2 Diff Service (`diff_service.py`)
- [ ] Fetch `model_zip` from S3 using `job_id`
- [ ] Extract all files from the ZIP into a `{ filename: content }` dict
- [ ] Compare each file in `edited_files` against the original
- [ ] Use Python `difflib.unified_diff()` to generate per-file diffs
- [ ] Concatenate all non-empty diffs into a single `diff_text` string
- [ ] Generate `improvement_notes` — a plain-English summary of what changed:
  - "Modified sections/hero.liquid: changed heading tag from h1 to h2, added padding variable"
  - "Modified assets/hero.css: replaced fixed height with min-height"
- [ ] Return: `{ "diff_text": "...", "improvement_notes": "...", "files_changed": [...] }`

### 10.3 Embedding & Vector Storage
- [ ] Embed `diff_text` using `text-embedding-3-small`
- [ ] Store to Vector DB: `{ job_id, embedding, tags (from job), improvement_notes, diff_text, system_prompt_version }`
- [ ] Log embedding cost to `cost_logs`

### 10.4 User ZIP Storage
- [ ] Package `edited_files` into a new ZIP using `zip_handler.py`
- [ ] Upload to S3 at `jobs/{job_id}/user_zip.zip`
- [ ] This **overwrites** any previous `user_zip` for this job — that is the intended behavior
- [ ] The `model_zip` at `jobs/{job_id}/model_zip.zip` is **never touched**

---

## 11. Backend — External Upload (POST /upload)

**File:** `routes/upload.py`

- [ ] Accept: `multipart/form-data` with a `zip_file` field
- [ ] Validate ZIP MIME type
- [ ] Validate `job_id` exists
- [ ] Extract files from uploaded ZIP
- [ ] Store as `user_zip` to S3 (same path as Save to Model — `jobs/{job_id}/user_zip.zip`)
- [ ] Call `diff_service.compute_diff(job_id, extracted_files)`
- [ ] Embed diff → Vector DB (same path as Save to Model)
- [ ] Return: `{ "status": "uploaded", "improvement_summary": "...", "files_changed": [...] }`

This is effectively the same outcome as Save to Model but triggered from an externally-edited ZIP file rather than in-editor changes.

---

## 12. Backend — Jobs & History APIs

**File:** `routes/jobs.py`

### 12.1 GET /jobs
- [ ] Return all jobs ordered by `created_at DESC`
- [ ] Each row includes: `job_id`, `tags`, `description`, `status`, `total_cost_usd`, `total_tokens`, `created_at`, `updated_at`
- [ ] Support query params: `?limit=20&offset=0` for pagination
- [ ] Support query param: `?status=done` for filtering

### 12.2 GET /jobs/{job_id}
- [ ] Return full job details including all metadata fields
- [ ] Include `section_image_provided` boolean
- [ ] Include `system_prompt_version` used for this job

### 12.3 GET /jobs/{job_id}/files
- [ ] Download `model_zip` from S3
- [ ] Extract all files
- [ ] Return as `{ "files": { "sections/name.liquid": "content", ... } }`
- [ ] Used by frontend to re-load a past job into the editor

### 12.4 GET /jobs/{job_id}/download/model
- [ ] Stream the `model_zip` from S3 as a file download response
- [ ] Content-Disposition: `attachment; filename="{tag}-model.zip"`

### 12.5 GET /jobs/{job_id}/download/user
- [ ] Stream the `user_zip` from S3
- [ ] Return 404 if no user_zip exists for this job yet

### 12.6 DELETE /jobs/{job_id}
- [ ] Delete S3 objects: `component_image`, `section_image`, `model_zip`, `user_zip`
- [ ] Delete all `cost_logs` rows for this job
- [ ] Delete the `jobs` row
- [ ] Delete any Vector DB entries with this `job_id`
- [ ] Return 204 No Content

---

## 13. Backend — Cost APIs

**File:** `routes/cost.py`

### 13.1 GET /cost/summary
Returns all-time aggregate stats:
```json
{
  "total_cost_usd": 12.47,
  "total_jobs": 52,
  "avg_cost_per_job": 0.24,
  "total_tokens": 387120,
  "by_provider": {
    "gpt-4o":                    { "input_tokens": 142100, "output_tokens": 26640, "cost_usd": 4.22 },
    "claude-sonnet-4-20250514":  { "input_tokens": 98200,  "output_tokens": 13490, "cost_usd": 4.97 },
    "text-embedding-3-small":    { "input_tokens": 210820, "output_tokens": 0,     "cost_usd": 0.004 }
  }
}
```
- [ ] Computed via SQL aggregate queries on `cost_logs` — not in-memory calculation
- [ ] Cache this response for 60 seconds (heavy query, not real-time)

### 13.2 GET /cost/jobs
Returns per-job cost summary list:
```json
[
  { "job_id": "...", "tags": ["hero"], "total_cost_usd": 0.24, "total_tokens": 7412, "created_at": "..." },
  ...
]
```
- [ ] Ordered by `created_at DESC`
- [ ] Supports pagination: `?limit=20&offset=0`

### 13.3 GET /jobs/{job_id}/cost
Returns full step-by-step breakdown for one job:
```json
{
  "job_id": "...",
  "total_cost_usd": 0.243,
  "total_tokens": 7412,
  "steps": [
    { "step": "image_desc", "model": "gpt-4o", "input_tokens": 2841, "output_tokens": 512, "cost_usd": 0.0122 },
    { "step": "vector_fetch", "model": "text-embedding-3-small", "input_tokens": 420, "output_tokens": 0, "cost_usd": 0.0000084 },
    { "step": "code_gen", "model": "claude-sonnet-4-20250514", "input_tokens": 3201, "output_tokens": 438, "cost_usd": 0.01622 }
  ]
}
```
- [ ] Fetched from `cost_logs` table, ordered by `recorded_at`

---

## 14. Backend — WebSocket (Real-time Progress)

**File:** `routes/ws.py`

### 14.1 WebSocket Manager
- [ ] Implement a `ConnectionManager` class:
  ```python
  class ConnectionManager:
      def __init__(self):
          self.active: dict[str, WebSocket] = {}  # job_id → websocket

      async def connect(self, job_id: str, ws: WebSocket)
      async def disconnect(self, job_id: str)
      async def send(self, job_id: str, data: dict)
  ```
- [ ] `manager` is a singleton shared across the app

### 14.2 WebSocket Endpoint
- [ ] `WS /ws/jobs/{job_id}/progress`
- [ ] On connect: register websocket in manager
- [ ] Keep connection alive with a heartbeat ping every 15 seconds
- [ ] On disconnect: remove from manager

### 14.3 Events Emitted

Each event is a JSON object. Emit these from the pipeline runner at each step:

```python
# After image_desc completes:
{ "step": "image_desc",   "status": "done",        "cost_so_far": 0.012,  "pct": 25 }

# After vector_fetch completes:
{ "step": "vector_fetch", "status": "done",        "cost_so_far": 0.013,  "pct": 40 }

# When code_gen starts:
{ "step": "code_gen",     "status": "in_progress", "cost_so_far": 0.013,  "pct": 40 }

# After code_gen completes:
{ "step": "code_gen",     "status": "done",        "cost_so_far": 0.029,  "pct": 85 }

# After packaging completes:
{ "step": "packaging",    "status": "done",        "cost_so_far": 0.029,  "pct": 95 }

# Final event — includes all file contents:
{
  "step": "complete",
  "status": "complete",
  "total_cost": 0.029,
  "pct": 100,
  "files": {
    "sections/hero.liquid": "...",
    "assets/hero.css": "...",
    "schema/hero.json": "..."
  }
}

# Error event:
{ "step": "error", "status": "error", "message": "GPT-4o API call failed: rate limit" }
```

- [ ] All events sent using `await manager.send(job_id, event_dict)`
- [ ] After `complete` or `error` event: server closes the WebSocket connection

---

## 15. Backend — Shared Services

### 15.1 `zip_handler.py`
- [ ] `create_zip(files: dict[str, str]) -> bytes` — creates in-memory ZIP from filename→content dict
- [ ] `extract_zip(zip_bytes: bytes) -> dict[str, str]` — extracts ZIP to filename→content dict
- [ ] `get_zip_file_list(zip_bytes: bytes) -> list[str]` — returns list of filenames without extracting

### 15.2 `cost_calculator.py`
- [ ] `PRICING` dict — single source of truth for all model rates
- [ ] `calculate_cost(model, input_tokens, output_tokens=0) -> float` — returns cost in USD, 6 decimal places
- [ ] `PRICING` must be the only place rates are defined in the entire codebase
- [ ] Update `PRICING` whenever API providers change rates — add a comment with the date of last update

```python
PRICING = {
    "gpt-4o": {
        "input":  0.0025 / 1000,   # Updated: May 2026
        "output": 0.010  / 1000,
    },
    "claude-sonnet-4-20250514": {
        "input":  0.003  / 1000,   # Updated: May 2026
        "output": 0.015  / 1000,
    },
    "text-embedding-3-small": {
        "input":  0.00002 / 1000,  # Updated: May 2026
        "output": 0.0,
    },
}
```

### 15.3 `preview_context.py`
- [ ] `build_mock_context(schema_json: str) -> dict` — parses schema.json and returns mock `section.settings` dict
- [ ] Handles all Shopify schema setting types (see section 5.3 for the full mapping)
- [ ] Returns `{ "section": { "settings": {...} } }` ready for LiquidJS

### 15.4 `diff_service.py`
- [ ] `compute_diff(job_id, edited_files) -> DiffResult` — fetches model_zip from S3, computes unified diff
- [ ] `generate_improvement_notes(diff_text) -> str` — summarizes what changed in plain English
- [ ] All diffs computed server-side — client-reported diffs are never trusted

---

## 16. AI Pipeline — Image Description (GPT-4o Vision)

### 16.1 Prompt Design
The system prompt sent to GPT-4o for image analysis must instruct it to produce output in this exact structure:

```markdown
## Layout Analysis
- Overall structure: [describe the top-level layout — grid, flex, single column, etc.]
- Container: [max-width, centering, padding]
- Column count: [if applicable]

## Component Breakdown
[For each visible component/element:]
- Element: [name]
- Type: [div, section, card, etc.]
- Position: [relative to container]
- Dimensions (approximate): [width%, height or aspect ratio]
- Content: [what text/images/icons are inside]

## Visual Design
- Background: [color, gradient, image]
- Typography: [heading size, body size, font weight]
- Colors: [primary, secondary, accent]
- Spacing: [approximate padding/gap values]
- Borders/shadows: [if present]

## Responsive Hints
- [Any responsive behavior visible or implied]
- [Mobile breakpoint considerations]

## Shopify-Specific Notes
- Section type: [hero / product-card / banner / etc.]
- Recommended schema settings: [suggest schema setting names based on content]
```

### 16.2 Two-Image Handling
- [ ] When both images are provided, GPT-4o receives them in a single API call
- [ ] First image labeled: `"Component Image — analyze this UI element in detail"`
- [ ] Second image labeled: `"Full Section Image — use this to understand the layout context, full width, column count, and how this component relates to the surrounding elements"`
- [ ] The description output should clearly separate component details from layout context

### 16.3 Output Validation
- [ ] Validate that the response is non-empty
- [ ] Check minimum length (> 200 characters) — too short means the model failed to analyze
- [ ] On empty or too-short response: retry once with a slightly modified prompt
- [ ] Log the raw GPT-4o response to the job's metadata for debugging

---

## 17. AI Pipeline — Code Generation (Claude)

### 17.1 Output Format Enforcement
Claude must be instructed to return files in a strictly parseable format. The system prompt must include:

```
When generating files, always use this exact format for each file:

=== FILE: {filepath} ===
{file content}
=== END FILE ===

Generate these files in this order:
1. sections/{section-name}.liquid
2. assets/{section-name}.css
3. assets/{section-name}.js (ONLY if JavaScript is genuinely required)
4. schema/{section-name}.json (ONLY if the section needs configurable settings)
```

### 17.2 File Parser
- [ ] Parse Claude's response by splitting on `=== FILE: ` and `=== END FILE ===` delimiters
- [ ] Extract filename and content from each block
- [ ] Strip leading/trailing whitespace from content
- [ ] Handle case where Claude includes markdown code fences (` ```liquid `) — strip them
- [ ] If `.js` file is empty or not generated: do not include it in the ZIP
- [ ] If `schema.json` is empty or not generated: do not include it in the ZIP

### 17.3 Section Name Extraction
- [ ] Extract a clean section name from the image description or user prompt
- [ ] Format: kebab-case, lowercase, max 40 characters
- [ ] Examples: `hero-section`, `product-card-grid`, `announcement-bar`
- [ ] Use this name consistently across all generated filenames

### 17.4 Tag Generation
- [ ] After code generation, ask Claude (in the same response or a brief follow-up) to generate 2–5 tags
- [ ] Tags used for: Job History display, Vector DB similarity filtering
- [ ] Format: lowercase kebab-case strings
- [ ] Examples: `["hero", "dark-theme", "cta-button"]`
- [ ] Alternatively: extract tags from the image description using a simple keyword match list

---

## 18. AI Pipeline — System Prompt Engineering

**File:** `backend/prompts/shopify-liquid-master-prompt-v1_4.md`

The system prompt is the engineering rulebook for Claude. It must be a comprehensive Markdown file that clearly states all rules. Every rule must be explained with a brief rationale so the model understands not just what to do but why.

### 18.1 Required Rules in System Prompt

All of the following must be explicitly stated in the system prompt:

**Liquid / HTML Rules:**
- [ ] No `<h1>` tags — reserved for theme-level `layout/theme.liquid`
- [ ] Use semantic HTML: `<section>`, `<article>`, `<header>`, `<nav>`, `<footer>`, `<main>` appropriately
- [ ] All images via Liquid filter: `{{ section.settings.image | image_url: width: 1200 | image_tag: loading: 'lazy', alt: section.settings.image_alt }}`
- [ ] All links use `{{ section.settings.button_url | link_to: section.settings.button_text }}`

**CSS Rules:**
- [ ] No `letter-spacing` property anywhere
- [ ] No fixed `height` — use `min-height` for any height-related constraints
- [ ] All spacing (padding, margin, gap) must be multiples of 8px: 8, 16, 24, 32, 40, 48, 64, 80, 96
- [ ] Use CSS custom properties (`--color-primary`) for colors — never hardcode hex values in CSS
- [ ] Responsive design: use `@media (max-width: 768px)` breakpoints

**Schema Rules:**
- [ ] No `color_scheme` setting type — it is not a valid Shopify schema type
- [ ] Group schema settings by component (not alphabetically): all heading settings together, then text settings, then image settings, etc.
- [ ] Every schema setting must have a `label` in plain English
- [ ] Every `image_picker` must have a corresponding `text` setting for the alt text
- [ ] `range` settings must include `min`, `max`, `step`, and `unit`

**JS Rules:**
- [ ] Create a `.js` file ONLY if the section genuinely requires interactive JavaScript (e.g. sliders, accordions, modals)
- [ ] Do NOT create a `.js` file for static layouts
- [ ] If JS is required: wrap all code in a `document.addEventListener('DOMContentLoaded', ...)` block

**Accessibility Rules:**
- [ ] All `<img>` tags must have an `alt` attribute (use schema setting or empty string for decorative images)
- [ ] All interactive elements must have `aria-label` if no visible text label
- [ ] Heading hierarchy must be correct: one `<h2>` per section, `<h3>` for sub-items
- [ ] Color contrast ratios must meet WCAG AA standards

### 18.2 System Prompt Versioning
- [ ] System prompt filename includes version: `shopify-liquid-master-prompt-v1_4.md`
- [ ] `SYSTEM_PROMPT_VERSION` env var must match the version in the filename
- [ ] When rules are updated: increment version, update filename, update env var
- [ ] Each `jobs` row stores `system_prompt_version` so you can know which ruleset was used for any given job

---

## 19. RAG / Vector Layer — Embedding & Retrieval

**File:** `services/vector_service.py`

### 19.1 Vector DB Setup (Pinecone)
- [ ] Create a Pinecone index named `liquid-improvements` (from `PINECONE_INDEX_NAME` env)
- [ ] Dimension: 1536 (matches `text-embedding-3-small` output)
- [ ] Metric: `cosine`
- [ ] Set up at app startup: check if index exists, create if not

### 19.2 Embed Function
- [ ] `async def embed(text: str) -> list[float]`
- [ ] Calls `openai.embeddings.create(model="text-embedding-3-small", input=text)`
- [ ] Returns the embedding vector as a list of floats
- [ ] Logs cost immediately after call
- [ ] Handles rate limit errors with exponential backoff (3 retries, 1s/2s/4s delays)

### 19.3 Store Improvement (`store_improvement`)
- [ ] `async def store_improvement(job_id, embedding, tags, improvement_notes, diff_text, system_prompt_version)`
- [ ] Upserts a record into Pinecone with:
  - `id`: `f"improvement_{job_id}"`
  - `values`: embedding vector
  - `metadata`: `{ "job_id", "tags", "improvement_notes", "diff_text", "system_prompt_version", "created_at" }`
- [ ] Note: Pinecone metadata has a 40KB limit — truncate `diff_text` if it exceeds 30KB

### 19.4 Query for Context (`get_vector_context`)
- [ ] `async def get_vector_context(query_text: str, tags: list[str], top_k: int = 3) -> str`
- [ ] Embed the query text
- [ ] Query Pinecone with `filter={"tags": {"$in": tags}}` and `top_k=top_k`
- [ ] If no tag matches: re-query without the tag filter (broader search)
- [ ] Format results as a context string (see section 9.3)
- [ ] Return empty string if no results — never fail generation because of missing vector context
- [ ] Log embedding cost

### 19.5 Vector DB Maintenance
- [ ] `async def delete_job_embeddings(job_id: str)` — deletes the improvement record for a job (called by DELETE /jobs endpoint)
- [ ] Add a note in the codebase: if `system_prompt_version` changes significantly, old embeddings may produce less relevant context since the underlying rules changed — consider re-indexing or filtering by version

---

## 20. RAG / Vector Layer — Diff & Learning Loop

**File:** `services/diff_service.py`

### 20.1 Diff Computation
- [ ] `compute_diff(job_id, edited_files) -> DiffResult`
- [ ] Fetch and extract `model_zip` from S3
- [ ] For each file in `edited_files`:
  - If the file exists in the original: compute unified diff
  - If the file is new (not in original): note as "Added file"
  - If a file from the original is missing: note as "Removed file"
- [ ] Produce a structured `DiffResult`:
  ```python
  @dataclass
  class DiffResult:
      diff_text: str          # full unified diff, all files concatenated
      improvement_notes: str  # plain English summary
      files_changed: list[str]
      files_added: list[str]
      files_removed: list[str]
  ```

### 20.2 Improvement Notes Generator
- [ ] Parse the diff to identify common patterns and produce human-readable notes
- [ ] Pattern recognition to check for:
  - Height → min-height changes
  - Hardcoded values → CSS variables
  - h1 → h2 tag changes
  - Added schema settings
  - Removed letter-spacing
  - Added aria-label attributes
  - Spacing corrections
- [ ] Format as a bulleted list of plain English sentences

### 20.3 Learning Loop Quality
- [ ] Only store improvements that have a meaningful diff (not empty diffs or whitespace-only changes)
- [ ] Minimum diff size threshold: at least 50 characters of actual code changes
- [ ] Skip embedding and storage if diff is below threshold
- [ ] Log a warning when diff is too small to be useful

---

## 21. Database — PostgreSQL Schema & Migrations

### 21.1 `jobs` Table
```sql
CREATE TABLE jobs (
    job_id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tags                  TEXT[],
    description           TEXT,
    user_prompt           TEXT NOT NULL,
    image_description     TEXT,
    section_image_provided BOOLEAN DEFAULT FALSE,
    status                VARCHAR(20) NOT NULL DEFAULT 'pending'
                              CHECK (status IN ('pending','processing','done','failed')),
    total_cost_usd        NUMERIC(12, 6) DEFAULT 0,
    total_tokens          INTEGER DEFAULT 0,
    system_prompt_version VARCHAR(20),
    created_at            TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at            TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_jobs_created_at ON jobs(created_at DESC);
CREATE INDEX idx_jobs_tags ON jobs USING GIN(tags);
```

### 21.2 `cost_logs` Table
```sql
CREATE TABLE cost_logs (
    log_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id        UUID NOT NULL REFERENCES jobs(job_id) ON DELETE CASCADE,
    step          VARCHAR(30) NOT NULL
                      CHECK (step IN ('image_desc','vector_fetch','code_gen','diff_embed')),
    model         VARCHAR(60) NOT NULL,
    input_tokens  INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    cost_usd      NUMERIC(12, 6) NOT NULL DEFAULT 0,
    recorded_at   TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_cost_logs_job_id ON cost_logs(job_id);
CREATE INDEX idx_cost_logs_model ON cost_logs(model);
```

### 21.3 Alembic Migrations
- [ ] Migration `001_create_jobs_table.py` — creates `jobs` table with all columns and indexes
- [ ] Migration `002_add_cost_log_table.py` — creates `cost_logs` table with FK and indexes
- [ ] Every schema change must go through a new migration — never edit tables directly
- [ ] Migrations are applied at app startup via `alembic upgrade head` in the deployment script

### 21.4 ORM Models (`models/job.py`, `models/cost_log.py`)
- [ ] Use SQLAlchemy async ORM
- [ ] `Job` model maps to `jobs` table with all columns as typed attributes
- [ ] `CostLog` model maps to `cost_logs` table
- [ ] `Job.cost_logs` relationship: `relationship("CostLog", back_populates="job", lazy="selectin")`
- [ ] `updated_at` auto-updates using `onupdate=func.now()`

---

## 22. Database — File Storage (S3 / R2)

### 22.1 S3 Service (`services/s3_service.py`)
- [ ] Async S3 client using `aioboto3`
- [ ] `async def upload_file(key: str, data: bytes, content_type: str) -> str` — returns the S3 key
- [ ] `async def download_file(key: str) -> bytes` — returns file bytes
- [ ] `async def delete_file(key: str)` — deletes object
- [ ] `async def file_exists(key: str) -> bool` — HEAD request to check existence
- [ ] `async def get_presigned_url(key: str, expires_in: int = 3600) -> str` — for direct downloads

### 22.2 Key Naming Convention
```
jobs/{job_id}/component_image.png
jobs/{job_id}/component_image.jpg
jobs/{job_id}/component_image.webp
jobs/{job_id}/section_image.png      (optional)
jobs/{job_id}/model_zip.zip          ← IMMUTABLE
jobs/{job_id}/user_zip.zip           ← overwritable
```
- [ ] Extension is preserved from the original upload
- [ ] S3 object tagging: model_zip gets tag `immutable=true` on upload
- [ ] Never delete or overwrite `model_zip` — guard this with an explicit check in the S3 service

### 22.3 Immutability Guard
```python
async def upload_model_zip(job_id: str, zip_bytes: bytes):
    key = f"jobs/{job_id}/model_zip.zip"
    if await file_exists(key):
        raise ImmutableFileError(f"model_zip for {job_id} already exists and cannot be overwritten")
    await upload_file(key, zip_bytes, "application/zip")
```
- [ ] `ImmutableFileError` is a custom exception that returns HTTP 409 Conflict

---

## 23. Cost Tracking — Full Implementation

### 23.1 Logging Pattern

After every single API call in the pipeline, log cost immediately:

```python
# Pattern to follow after every API call:
usage = response.usage
cost = calculate_cost(
    model=MODEL_NAME,
    input_tokens=usage.input_tokens,      # or .prompt_tokens for OpenAI
    output_tokens=usage.output_tokens,    # or .completion_tokens for OpenAI
)
await db.execute(insert(CostLog).values(
    job_id=job_id,
    step=STEP_NAME,
    model=MODEL_NAME,
    input_tokens=usage.input_tokens,
    output_tokens=usage.output_tokens,
    cost_usd=cost,
))
```

- [ ] This pattern is used in: `image_description.py`, `code_generation.py`, `vector_service.py` (query), `vector_service.py` (diff embed)
- [ ] Cost is never batched — always logged immediately after the call
- [ ] If `ENABLE_COST_TRACKING=false`: skip DB insert but still calculate cost for the WebSocket event

### 23.2 Job Total Update
- [ ] After all pipeline steps complete, compute the job total from the cost_logs:
  ```sql
  SELECT SUM(cost_usd), SUM(input_tokens + output_tokens)
  FROM cost_logs WHERE job_id = $1
  ```
- [ ] Update `jobs.total_cost_usd` and `jobs.total_tokens` with these sums

### 23.3 Cost Guard
- [ ] If `MAX_COST_PER_JOB_USD` is set: check after each step whether `cost_so_far >= MAX_COST_PER_JOB_USD`
- [ ] If threshold exceeded: abort remaining pipeline steps, update job status to `failed`, emit WS error event with message "Job aborted: cost limit reached ($X.XX)"

### 23.4 Cost Alert
- [ ] If `COST_ALERT_THRESHOLD_USD` is set: after each job completes, query the all-time total
- [ ] If total exceeds threshold: log a WARNING at the Python logger level (can be extended to send email/webhook)

---

## 24. Testing

### 24.1 Backend Unit Tests
- [ ] `test_cost_calculator.py` — test `calculate_cost()` for each model, edge cases (0 tokens, missing model)
- [ ] `test_diff_service.py` — test diff computation with known input/output pairs
- [ ] `test_zip_handler.py` — test ZIP create/extract roundtrip
- [ ] `test_mock_context.py` — test each schema setting type mapping
- [ ] `test_file_parser.py` — test Claude output parser with edge cases (missing files, malformed delimiters)

### 24.2 Backend Integration Tests
- [ ] `test_generate_endpoint.py` — mock GPT-4o and Claude, test full pipeline flow from POST /generate
- [ ] `test_save_to_model.py` — mock S3 and Pinecone, test diff + embed flow
- [ ] `test_cost_endpoints.py` — seed cost_logs, verify summary and per-job responses
- [ ] `test_websocket.py` — test WebSocket events are emitted in correct order with correct fields

### 24.3 Frontend Tests
- [ ] `AgentState.test.ts` — test all state transitions in `useAgentState`, including illegal transitions
- [ ] `MockContextBuilder.test.ts` — test each schema type produces correct mock value
- [ ] `CostBadge.test.tsx` — test formatting for various cost amounts
- [ ] `api.test.ts` — mock fetch, test all API client functions handle errors correctly

### 24.4 End-to-End Tests
- [ ] E2E test: full generation flow (upload image → generate → files appear in editor → preview renders → Save to Model succeeds)
- [ ] E2E test: job history load (open past job → files load into editor → preview renders)
- [ ] E2E test: external upload (download ZIP → upload ZIP → history shows updated)
- [ ] Tools: Playwright or Cypress

---

## 25. DevOps & Deployment

### 25.1 Docker
- [ ] `Dockerfile` for backend — Python 3.11, installs deps, runs `uvicorn`
- [ ] `Dockerfile` for frontend — Node 20, builds Next.js, serves with `next start`
- [ ] `docker-compose.yml` for local development:
  - `backend` service
  - `frontend` service
  - `postgres` service (PostgreSQL 15)
  - All linked with a shared network, env vars from `.env`

### 25.2 Database Migrations on Deploy
- [ ] Run `alembic upgrade head` as part of the backend startup script (before `uvicorn` starts)
- [ ] Never run migrations manually in production

### 25.3 S3 / R2 Setup Checklist
- [ ] Bucket created with public access blocked
- [ ] CORS policy on bucket allows GET from the frontend domain (for presigned URL downloads)
- [ ] Bucket versioning: enable on model_zip path prefix as an additional safety net
- [ ] IAM policy: backend service account has `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject` only on the specific bucket

### 25.4 Pinecone Setup Checklist
- [ ] Index `liquid-improvements` created with dimension=1536, metric=cosine
- [ ] Environment matches `PINECONE_ENV` in `.env`
- [ ] Starter plan sufficient for development; upgrade for production load

---

## 26. Engineering Rules & Non-Negotiables

These rules are absolute. No exceptions.

### Code Architecture
- All Python service functions are `async def`
- No business logic in route files — routes only call services
- `PRICING` dict in `cost_calculator.py` is the ONLY place rates are defined in the entire codebase
- All file diffs computed server-side — never accept or trust client-reported diffs
- All API errors return structured JSON: `{ "error": string, "detail": string }`

### Data Integrity
- `model_zip` is IMMUTABLE after creation — no code path may overwrite or delete it except `DELETE /jobs/{id}`
- Every API call logs its cost immediately — no batching, no skipping
- `job_id` is a UUID generated server-side — never trust a client-provided job_id as authoritative

### Shopify Liquid Standards (enforced in system prompt and in code review)
- No `<h1>` inside any section template
- No `letter-spacing` in any CSS file
- No fixed `height` in CSS — always `min-height`
- Spacing values must be multiples of 8px
- No `color_scheme` in schema
- Schema settings grouped by component, not alphabetical
- JS file only when interactive behavior genuinely required
- Images always via Liquid `image_url | image_tag` filter chain

### Frontend
- No direct fetch calls in components — all API calls go through `lib/api.ts`
- No component handles both UI rendering and API calls — keep them separate
- All async operations have a loading state and an error state

---

## 27. Master Task Checklist

Use this as a sprint/progress tracker. Check off items as they are completed.

### Phase 1 — Foundation
- [ ] Repo structure, .env, config
- [ ] Backend: FastAPI app, CORS, error handling
- [ ] Database: PostgreSQL setup, Alembic migrations, `jobs` + `cost_logs` tables
- [ ] S3 service: upload, download, delete, immutability guard
- [ ] Frontend: Next.js project, Tailwind, 3-panel layout shell (static, no logic yet)

### Phase 2 — AI Pipeline Core
- [ ] `image_description.py`: GPT-4o Vision call with two-image support
- [ ] `code_generation.py`: Claude call, file parser, section name extractor
- [ ] `zip_handler.py`: ZIP create/extract
- [ ] `cost_calculator.py`: PRICING dict, calculate_cost()
- [ ] `POST /generate` route + pipeline runner (Steps 1–5)
- [ ] System prompt `shopify-liquid-master-prompt-v1_4.md` fully written

### Phase 3 — WebSocket & Real-time
- [ ] `ConnectionManager` class
- [ ] `WS /ws/jobs/{job_id}/progress` endpoint
- [ ] Pipeline emits correct events at each step
- [ ] Frontend `useWebSocket.ts` hook
- [ ] Progress bar in agent chat driven by WS events
- [ ] Live cost ticker driven by WS events

### Phase 4 — Frontend IDE
- [ ] Agent chat: conversation thread, state machine, all states
- [ ] Image upload zones (component + section)
- [ ] Monaco Editor integration with custom Liquid language
- [ ] File Explorer tree
- [ ] File tabs with unsaved indicators
- [ ] Preview iframe with LiquidJS rendering
- [ ] Viewport switcher
- [ ] `MockContextBuilder.ts`

### Phase 5 — RAG / Vector Layer
- [ ] Pinecone setup + index creation
- [ ] `embed()` function
- [ ] `store_improvement()` function
- [ ] `get_vector_context()` function (with tag filtering)
- [ ] Vector context injected into Claude prompt in Step 3
- [ ] `diff_service.py` — unified diff computation
- [ ] `improvement_notes` generator

### Phase 6 — Save to Model & Upload
- [ ] `POST /jobs/{id}/save-to-model` route + service
- [ ] Save to Model button in right panel
- [ ] Full flow: edit → save → diff → embed → store
- [ ] `POST /jobs/{id}/upload` route (external ZIP)

### Phase 7 — Cost Tracking & Jobs API
- [ ] Cost logging on every API call
- [ ] `GET /cost/summary` endpoint
- [ ] `GET /cost/jobs` endpoint
- [ ] `GET /jobs/{id}/cost` endpoint
- [ ] `CostDashboard.tsx` component
- [ ] `CostBadge.tsx` on history items
- [ ] Cost summary in right panel

### Phase 8 — History, Polish & Testing
- [ ] `GET /jobs` + `GET /jobs/{id}/files` endpoints
- [ ] Job History sidebar in left panel
- [ ] Load past job into editor from history
- [ ] Download model/user ZIP buttons
- [ ] DELETE /jobs endpoint
- [ ] Backend unit tests (all services)
- [ ] Frontend unit tests (agent state, mock context, API client)
- [ ] E2E test: full generation flow
- [ ] Docker setup + docker-compose
- [ ] Final README review

---

*Last updated: May 2026 | Version 2.0 | Matches README v2.0*
