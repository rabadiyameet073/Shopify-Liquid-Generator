# 🛍️ Shopify Liquid Generator v2.0 — Complete Task List

> **Who is this for?** This document is the full implementation task list broken down by category. Every task has a description explaining *what* it is, *why* it matters, and *what "done" looks like*. It is written so a developer who is new to the project can pick up any task and understand it without needing to ask questions first.

> **How to read this:** Tasks are grouped by area (Frontend, Backend, Database, AI/ML, Storage, Infrastructure). Each area has main tasks numbered like `F-01`, `B-01`, etc., with sub-tasks listed under them. Start with the Setup section before anything else.

---

## 📋 Task Categories

| Code | Category | What It Covers |
|---|---|---|
| `S` | Setup & Infrastructure | Project scaffolding, environment, CI/CD |
| `F` | Frontend | React/TypeScript UI, components, hooks, state |
| `B` | Backend | FastAPI routes, services, pipeline logic |
| `DB` | Database | PostgreSQL tables, Alembic migrations, queries |
| `RAG` | AI / RAG / Vector | AI API integrations, embeddings, Vector DB |
| `ST` | Storage | S3/R2 file storage, ZIP handling |
| `WS` | WebSocket | Real-time connection, progress streaming |
| `API` | API Design | Endpoint contracts, error handling, validation |
| `TEST` | Testing | Unit tests, integration tests, E2E |

---

## 🚀 S — Setup & Infrastructure

These tasks must be completed first. Nothing else works without them.

---

### S-01 · Initialize Repository Structure
**What it is:** Create the base folder structure for the entire project.
**Why it matters:** A consistent folder structure makes it easier for every developer to know where to find files. The structure also enforces separation of concerns — frontend code never touches backend code.
**Done when:** The repository exists with the following top-level structure:
```
shopify-liquid-generator/
├── backend/
│   ├── routes/
│   ├── services/
│   ├── models/
│   ├── prompts/
│   └── tests/
├── frontend/
│   └── src/
│       ├── components/
│       ├── hooks/
│       ├── lib/
│       └── types/
├── alembic/
│   └── versions/
├── .env.example
├── requirements.txt
└── README.md
```

Sub-tasks:
- [ ] Create `/backend` directory with all sub-folders
- [ ] Create `/frontend` with Vite + React scaffold
- [ ] Create `/alembic` directory
- [ ] Add `.gitignore` (ignore `.env`, `__pycache__`, `node_modules`, `*.zip`)
- [ ] Add `.env.example` with all required variable names (values left blank)
- [ ] Add top-level `README.md`

---

### S-02 · Backend Python Environment Setup
**What it is:** Set up the Python virtual environment and install all required dependencies.
**Why it matters:** All developers need to run the exact same library versions. `requirements.txt` pins versions so "it works on my machine" problems are avoided.
**Done when:** `pip install -r requirements.txt` runs without errors and `uvicorn main:app --reload` starts the server.

Sub-tasks:
- [ ] Create `requirements.txt` with all dependencies:
  - `fastapi` — web framework
  - `uvicorn` — ASGI server to run FastAPI
  - `sqlalchemy` — ORM for database access
  - `alembic` — database migrations
  - `psycopg2-binary` — PostgreSQL driver
  - `openai` — OpenAI API client (GPT-4o + embeddings)
  - `anthropic` — Anthropic API client (Claude)
  - `pinecone-client` — Vector DB client
  - `boto3` — AWS S3 client
  - `python-multipart` — for handling file uploads in FastAPI
  - `python-dotenv` — for reading `.env` files
  - `httpx` — for async HTTP calls
- [ ] Create Python virtual environment (`python -m venv venv`)
- [ ] Document activation steps in README

---

### S-03 · Frontend Environment Setup
**What it is:** Initialize the React + TypeScript frontend project using Vite as the build tool and Tailwind CSS for styling.
**Why it matters:** The frontend is a pure client-side single-page application — there is no server-side rendering needed, so Vite is used instead of Next.js. Vite starts instantly, reloads fast on every file save, and has zero config overhead. Tailwind CSS provides utility classes that make building the IDE layout fast and consistent without writing any custom CSS files.
**Done when:** `npm run dev` starts the Vite dev server at `http://localhost:5173` with no console errors, and a Tailwind-styled element renders correctly.

Sub-tasks:
- [ ] Scaffold the project with Vite + React + TypeScript:
  ```bash
  npm create vite@latest frontend -- --template react-ts
  cd frontend && npm install
  ```
- [ ] Install and configure Tailwind CSS:
  ```bash
  npm install -D tailwindcss postcss autoprefixer
  npx tailwindcss init -p
  ```
  - In `tailwind.config.js` set `content: ["./index.html", "./src/**/*.{ts,tsx}"]`
  - Add `@tailwind base; @tailwind components; @tailwind utilities;` to the top of `src/index.css`
- [ ] Install Monaco Editor: `npm install @monaco-editor/react`
- [ ] Install LiquidJS for live preview: `npm install liquidjs`
- [ ] Install resizable panel library: `npm install react-resizable-panels`
- [ ] Confirm Tailwind works: add `className="bg-blue-500 text-white p-4"` to `App.tsx` and verify it renders styled in browser
- [ ] Confirm TypeScript strict mode is on in `tsconfig.json` (Vite includes this by default — just verify `"strict": true` is present)
- [ ] Set up environment variables in a `.env` file at the frontend root:
  - Vite exposes only variables prefixed with `VITE_` to the browser — use `VITE_API_BASE_URL` and `VITE_WS_BASE_URL`
  - Access them in code as `import.meta.env.VITE_API_BASE_URL` (NOT `process.env` — that's Node.js/Next.js syntax)

---

### S-04 · Environment Variables Configuration
**What it is:** Define and document all environment variables the project needs.
**Why it matters:** API keys, database URLs, and S3 bucket names differ between development and production. Environment variables keep secrets out of the codebase.
**Done when:** Every developer can copy `.env.example` to `.env`, fill in their own keys, and have the app work.

Variables needed:
```env
OPENAI_API_KEY=              # For GPT-4o Vision + Embeddings
ANTHROPIC_API_KEY=           # For Claude code generation
PINECONE_API_KEY=            # For Vector DB
PINECONE_ENV=                # e.g. us-east-1
PINECONE_INDEX_NAME=         # e.g. liquid-improvements
S3_BUCKET_NAME=              # Your S3/R2 bucket name
S3_REGION=                   # e.g. ap-south-1
AWS_ACCESS_KEY_ID=           # AWS credentials
AWS_SECRET_ACCESS_KEY=       # AWS credentials
DATABASE_URL=                # PostgreSQL connection string
SECRET_KEY=                  # App secret for security
CORS_ORIGINS=                # e.g. http://localhost:3000
ENABLE_COST_TRACKING=true
MAX_COST_PER_JOB_USD=2.00
COST_ALERT_THRESHOLD_USD=10.00
VITE_API_BASE_URL=           # e.g. http://localhost:8000
VITE_WS_BASE_URL=            # e.g. ws://localhost:8000
```

Sub-tasks:
- [ ] Create `backend/config.py` that loads all variables from `.env` using `python-dotenv`
- [ ] Add validation: raise clear error messages if required variables are missing
- [ ] Create `.env.example` with placeholder values and inline comments

---

### S-05 · FastAPI Application Entry Point
**What it is:** Create `backend/main.py` — the file that starts the entire backend server.
**Why it matters:** This is the root of the backend. It configures CORS (so the frontend can talk to the backend), registers all route files, and starts the WebSocket server.
**Done when:** Starting uvicorn on port 8000 returns `{ "status": "ok" }` at `GET /health`.

Sub-tasks:
- [ ] Create `main.py` with a FastAPI instance
- [ ] Add CORS middleware with `CORS_ORIGINS` from config
- [ ] Import and register all route modules (`generate`, `jobs`, `upload`, `save_to_model`, `cost`, `ws`)
- [ ] Add `GET /health` endpoint that returns `{ "status": "ok" }`

---

## 🗄️ DB — Database Tasks

These tasks set up the data storage layer. The backend cannot save anything without these.

---

### DB-01 · PostgreSQL Database Setup
**What it is:** Create a PostgreSQL database instance (locally for development, cloud for production).
**Why it matters:** PostgreSQL is where all job metadata and cost logs are permanently stored. Without a running database, the backend will fail to start.
**Done when:** The `DATABASE_URL` in `.env` points to a live PostgreSQL instance and a connection test passes.

Sub-tasks:
- [ ] Install PostgreSQL locally OR set up a cloud instance (Supabase, Railway, or AWS RDS)
- [ ] Create a database named `liquid_gen`
- [ ] Create a database user with read/write permissions
- [ ] Test connection with: `psql postgresql://user:password@localhost:5432/liquid_gen`

---

### DB-02 · SQLAlchemy ORM Setup
**What it is:** Create `backend/db.py` — the file that manages the database connection and provides a session factory.
**Why it matters:** SQLAlchemy is the Python library that lets you work with databases using Python objects instead of raw SQL. Every backend service uses `db.py` to get a database connection.
**Done when:** Importing `from db import get_session` works without errors.

Sub-tasks:
- [ ] Create `db.py` with SQLAlchemy `engine` using `DATABASE_URL`
- [ ] Create a `SessionLocal` factory
- [ ] Create a `get_session` dependency function (used by FastAPI route handlers)
- [ ] Create a `Base` class that all database models will inherit from

---

### DB-03 · `jobs` Table — SQLAlchemy Model & Migration
**What it is:** Define the `jobs` table in Python code and create an Alembic migration file to create it in the database.
**Why it matters:** Every generation job must be tracked with a row in this table. It is the central record that links together all files, costs, and metadata for a job.
**Done when:** Running `alembic upgrade head` creates the `jobs` table with all required columns.

Sub-tasks:
- [ ] Create `backend/models/job.py` with SQLAlchemy model class `Job` containing:
  - `job_id` (UUID, primary key, auto-generated)
  - `tags` (ARRAY of TEXT)
  - `description` (TEXT)
  - `user_prompt` (TEXT)
  - `image_description` (TEXT)
  - `section_image_provided` (BOOLEAN, default False)
  - `status` (ENUM: pending/processing/done/failed, default pending)
  - `total_cost_usd` (NUMERIC with 6 decimal places, default 0)
  - `total_tokens` (INTEGER, default 0)
  - `system_prompt_version` (VARCHAR)
  - `created_at` (TIMESTAMP, auto-set to now)
  - `updated_at` (TIMESTAMP, auto-updated on change)
- [ ] Create Alembic migration: `alembic revision --autogenerate -m "create_jobs_table"`
- [ ] Review and apply migration: `alembic upgrade head`

---

### DB-04 · `cost_logs` Table — SQLAlchemy Model & Migration
**What it is:** Define the `cost_logs` table in Python code and create an Alembic migration file.
**Why it matters:** Every single AI API call gets one row here immediately after it completes. This is how you know exactly what was spent at every step of every job.
**Done when:** The `cost_logs` table exists in the database with a foreign key linking to `jobs`.

Sub-tasks:
- [ ] Create `backend/models/cost_log.py` with SQLAlchemy model class `CostLog` containing:
  - `log_id` (UUID, primary key)
  - `job_id` (UUID, foreign key → `jobs.job_id`)
  - `step` (ENUM: image_desc/vector_fetch/code_gen/diff_embed)
  - `model` (VARCHAR — e.g. "gpt-4o")
  - `input_tokens` (INTEGER)
  - `output_tokens` (INTEGER, default 0)
  - `cost_usd` (NUMERIC with 6 decimal places)
  - `recorded_at` (TIMESTAMP, auto-set to now)
- [ ] Create Alembic migration: `alembic revision --autogenerate -m "add_cost_log_table"`
- [ ] Apply migration: `alembic upgrade head`

---

### DB-05 · Pydantic Request/Response Schemas
**What it is:** Create `backend/models/schemas.py` — Pydantic models that define the shape of data coming in from API requests and going out in responses.
**Why it matters:** Pydantic validates incoming data automatically. If a request is missing a required field or has the wrong data type, FastAPI returns a clear error before any code runs.
**Done when:** All API endpoints can import and use their corresponding request/response schemas.

Sub-tasks:
- [ ] Create `GenerateRequest` schema (job_id, prompt, file info)
- [ ] Create `JobResponse` schema (all job fields)
- [ ] Create `CostLogResponse` schema
- [ ] Create `SaveToModelRequest` schema (job_id + dict of filename → file content)
- [ ] Create `SaveToModelResponse` schema (status + improvement summary)

---

## ⚙️ B — Backend Tasks

The backend is the server that runs the AI pipeline, talks to the database, and serves files. All backend code is async Python using FastAPI.

---

### B-01 · Cost Calculator Service
**What it is:** Create `backend/services/cost_calculator.py` — the single source of truth for all AI pricing rates and cost calculations.
**Why it matters:** AI pricing changes. If rates are hardcoded in multiple places, you have to hunt them down one by one when they change. One file = one update.
**Done when:** `calculate_cost("gpt-4o", input_tokens=1000, output_tokens=200)` returns the correct USD amount.

Sub-tasks:
- [ ] Create the `PRICING` dictionary with current rates for all three models:
  - `gpt-4o`: input $0.0025/1k tokens, output $0.010/1k tokens
  - `claude-sonnet-4-20250514`: input $0.003/1k, output $0.015/1k
  - `text-embedding-3-small`: input $0.00002/1k, output $0.0
- [ ] Create `calculate_cost(model, input_tokens, output_tokens=0) -> float` function
- [ ] Write unit tests for the function with known input/output combinations

---

### B-02 · Image Description Service (GPT-4o Vision)
**What it is:** Create `backend/services/image_description.py` — an async function that sends images to OpenAI GPT-4o and returns a structured Markdown description.
**Why it matters:** This is Step 1 of the generation pipeline. The quality of the image description directly impacts the quality of the final code. If GPT-4o's description misses layout details, Claude will generate incorrect CSS.
**Done when:** Calling `describe_image(component_image_bytes, section_image_bytes=None)` returns a Markdown string describing the UI layout.

Sub-tasks:
- [ ] Create async function `describe_image(component_image, section_image=None) -> str`
- [ ] Convert image bytes to base64 for the OpenAI API call
- [ ] Build the prompt: ask GPT-4o for div hierarchy, colors, typography, spacing, responsive hints
- [ ] Handle both single-image and two-image cases
- [ ] Extract token counts from the API response
- [ ] Return `(description_text, input_tokens, output_tokens)` tuple
- [ ] Write a unit test with a mock image and mock OpenAI response

---

### B-03 · Code Generation Service (Claude)
**What it is:** Create `backend/services/code_generation.py` — an async function that sends the full context bundle to Claude and receives all the generated code files.
**Why it matters:** This is the core of the product — Claude writes the actual Shopify Liquid, CSS, JS, and JSON files. The function must correctly load the system prompt, assemble the context, call the Claude API, and parse the response back into individual files.
**Done when:** Calling `generate_code(image_desc, user_prompt, vector_context, system_prompt_version)` returns a dictionary mapping filenames to file contents.

Sub-tasks:
- [ ] Load system prompt from `prompts/shopify-liquid-master-prompt-v1_4.md` at startup
- [ ] Build the full user message: image description + section image description + user prompt + vector context
- [ ] Call Anthropic Claude API with `model="claude-sonnet-4-20250514"`, `max_tokens=4096`
- [ ] Parse Claude's response to extract individual files (the response will contain multiple code blocks)
- [ ] Return `(files_dict, input_tokens, output_tokens)` where `files_dict = { "sections/hero.liquid": "...", "assets/hero.css": "..." }`
- [ ] Handle the case where Claude doesn't generate a JS file (it's optional)
- [ ] Write unit test with mocked Anthropic response

---

### B-04 · ZIP Handler Service
**What it is:** Create `backend/services/zip_handler.py` — functions for creating ZIPs from file dictionaries and extracting ZIPs back into file dictionaries.
**Why it matters:** Both the model ZIP (created after generation) and the user ZIP (created after save-to-model) are standard ZIP archives with a specific folder structure. This service handles all ZIP operations so the rest of the backend doesn't have to worry about it.
**Done when:** `create_zip(files_dict) -> bytes` and `extract_zip(zip_bytes) -> files_dict` both work correctly.

Sub-tasks:
- [ ] Create `create_zip(files: dict[str, str]) -> bytes` using Python's `zipfile` module
  - Accepts `{ "sections/hero.liquid": "...", "assets/hero.css": "..." }`
  - Returns the ZIP as raw bytes
- [ ] Create `extract_zip(zip_bytes: bytes) -> dict[str, str]`
  - Accepts raw ZIP bytes
  - Returns the same filename → content dict
- [ ] Ensure the Shopify folder structure is maintained (`sections/`, `assets/`, `schema/`, `meta/`)
- [ ] Write unit tests for both functions (create a ZIP then extract it and verify contents match)

---

### B-05 · Diff Service
**What it is:** Create `backend/services/diff_service.py` — a function that computes the differences between two sets of files (original model output vs. user-edited files).
**Why it matters:** The diff is what gets embedded into the Vector Database. It must be computed server-side (never trusted from the client) because it is the "training signal" that teaches the AI what was improved.
**Done when:** `compute_diff(original_files, edited_files) -> (diff_text, improvement_notes)` returns an accurate diff and a human-readable summary.

Sub-tasks:
- [ ] Create `compute_diff(original: dict, edited: dict) -> (str, str)` using Python's `difflib` module
- [ ] Generate unified diff format (the `---`/`+++` format) for human readability
- [ ] Generate a plain-English improvement summary (e.g. "3 CSS values changed: height → min-height, 2 color hardcodes → CSS variables")
- [ ] Handle added files (in edited but not in original)
- [ ] Handle deleted files (in original but not in edited)
- [ ] Write unit tests with known before/after file contents

---

### B-06 · Preview Context Service
**What it is:** Create `backend/services/preview_context.py` — a function that reads a `schema.json` file and generates mock Shopify data for each setting.
**Why it matters:** The live preview uses LiquidJS to render the `.liquid` file. LiquidJS needs `section.settings` data to fill in Liquid variables like `{{ section.settings.heading }}`. This service generates that mock data automatically from the schema.
**Done when:** `generate_preview_context(schema_json: str) -> dict` returns a `section.settings` dict with sensible defaults for every setting.

Sub-tasks:
- [ ] Parse the `schema.json` string into a Python dict
- [ ] Iterate over each setting and generate a mock value based on its `type`:
  - `text` → `"Sample heading text"`
  - `richtext` → `"<p>Sample paragraph content</p>"`
  - `image_picker` → URL to a 300×200 placeholder image
  - `color` → `"#000000"`
  - `range` → midpoint of `min` and `max`
  - `checkbox` → `true`
  - `select` → first option's value
  - `url` → `"#"`
- [ ] Return `{ "settings": { "heading": "Sample heading text", ... } }`
- [ ] Write unit tests with a sample schema

---

### B-07 · Main Generation Pipeline (POST /generate Route)
**What it is:** Create `backend/routes/generate.py` — the route that orchestrates the full 5-step generation pipeline.
**Why it matters:** This is the most important endpoint in the entire backend. It ties together all five services (image description, vector fetch, code generation, ZIP creation, DB writes) into one cohesive workflow.
**Done when:** `POST /generate` with valid image files and a prompt returns `{ "job_id": "...", "files": {...}, "total_cost_usd": 0.029 }`.

Sub-tasks:
- [ ] Create `POST /generate` route accepting `multipart/form-data` with:
  - `component_image` (required): the component screenshot file
  - `section_image` (optional): the full-section screenshot file
  - `user_prompt` (required): the customization instructions text
- [ ] Step 0: Generate UUID for `job_id`, create job row in DB with status `processing`
- [ ] Step 1: Call `image_description.describe_image()`, log cost to `cost_logs`
- [ ] Step 2: Call `vector_service.fetch_context()`, log cost to `cost_logs`
- [ ] Step 3: Call `code_generation.generate_code()`, log cost to `cost_logs`
- [ ] Step 4: Call `zip_handler.create_zip()` to package files
- [ ] Step 5 (parallel):
  - Upload images to S3 (`storage_service.upload_image()`)
  - Upload model ZIP to S3 (`storage_service.upload_zip()`) — mark as immutable
  - Update job row in DB: status=`done`, total_cost, total_tokens
- [ ] Send WebSocket notifications after each step (call the WS manager)
- [ ] Return the completed job data
- [ ] Handle errors gracefully: if any step fails, set job status to `failed` and return a structured error

---

### B-08 · Save to Model Route
**What it is:** Create `backend/routes/save_to_model.py` — the route that processes user edits and stores them in the Vector Database.
**Why it matters:** This is the feedback loop. Without this, the system never learns from user corrections.
**Done when:** `POST /jobs/{job_id}/save-to-model` saves the user ZIP, computes the diff, embeds it, and returns a summary.

Sub-tasks:
- [ ] Accept `{ "edited_files": { "filename": "content", ... } }` in request body
- [ ] Fetch the original `model_zip` bytes from S3
- [ ] Extract original files from model ZIP using `zip_handler.extract_zip()`
- [ ] Compute diff using `diff_service.compute_diff(original, edited)`
- [ ] Embed diff text using `vector_service.embed_and_store()`
- [ ] Package edited files into `user_zip` using `zip_handler.create_zip()`
- [ ] Upload `user_zip` to S3 (overwrite if exists)
- [ ] Return `{ "status": "saved", "improvement_summary": "..." }`

---

### B-09 · Jobs Routes (List, Get, Delete, Download)
**What it is:** Create `backend/routes/jobs.py` with all CRUD operations for jobs.
**Done when:** All four job management endpoints work correctly.

Sub-tasks:
- [ ] `GET /jobs` — Query all rows from `jobs` table, return list with cost badges
- [ ] `GET /jobs/{job_id}` — Return full job details including file list
- [ ] `GET /jobs/{job_id}/files` — Return all file contents (load from S3 ZIP or DB)
- [ ] `GET /jobs/{job_id}/download/model` — Stream `model_zip` from S3 as a file download
- [ ] `GET /jobs/{job_id}/download/user` — Stream `user_zip` from S3, return 404 if no user edits exist
- [ ] `DELETE /jobs/{job_id}` — Delete S3 files + database rows, return `{ "deleted": true }`

---

### B-10 · Cost Routes
**What it is:** Create `backend/routes/cost.py` with all cost reporting endpoints.
**Done when:** Cost data is queryable and the per-job breakdown matches what's in `cost_logs`.

Sub-tasks:
- [ ] `GET /cost/summary` — Aggregate `cost_logs` by model, return totals per provider
- [ ] `GET /cost/jobs` — Join `jobs` and `cost_logs`, return per-job totals
- [ ] `GET /jobs/{job_id}/cost` — Return all `cost_logs` rows for a job plus computed totals

---

### B-11 · External Upload Route
**What it is:** Create `backend/routes/upload.py` — accepts a ZIP file uploaded by the user as their edited version.
**Done when:** `POST /jobs/{job_id}/upload` accepts a `.zip` file, stores it as `user_zip`, computes diff, embeds in Vector DB.

Sub-tasks:
- [ ] Accept multipart form with `zip_file` field
- [ ] Validate it is a valid ZIP file
- [ ] Extract contents with `zip_handler.extract_zip()`
- [ ] Reuse the same diff + embed flow as B-08
- [ ] Store as `user_zip` in S3

---

### B-12 · Engineering Rules: No Business Logic in Routes
**What it is:** A code quality rule, not a specific file. Routes must only call services — no actual logic inside route functions.
**Why it matters:** Routes that contain business logic become unmaintainable. Keeping routes thin and services fat means logic can be tested in isolation.
**Done when:** All route files contain only: request parsing, service calls, and response formatting.

---

## 🔌 WS — WebSocket Tasks

---

### WS-01 · WebSocket Connection Manager
**What it is:** Create a `ConnectionManager` class in `backend/routes/ws.py` that manages active WebSocket connections and allows the pipeline to send messages to the browser.
**Why it matters:** Multiple jobs could be running simultaneously (for different users). The manager ensures each WebSocket message goes to the right connection.
**Done when:** The pipeline can call `manager.send_progress(job_id, message)` from anywhere in the backend and the correct browser receives it.

Sub-tasks:
- [ ] Create `ConnectionManager` class with:
  - `active_connections: dict[str, WebSocket]` — maps `job_id` → WebSocket
  - `connect(job_id, websocket)` — adds connection
  - `disconnect(job_id)` — removes connection
  - `send_progress(job_id, data: dict)` — sends JSON to the connection for that job_id
- [ ] Create `WS /ws/jobs/{job_id}/progress` endpoint that upgrades the connection
- [ ] Handle disconnection gracefully (client closes browser tab)

---

### WS-02 · Pipeline WebSocket Notifications
**What it is:** After each step of the generation pipeline completes, send a WebSocket message with the step result, cost, and status.
**Done when:** The frontend progress bar and cost ticker update correctly as each pipeline step completes.

Sub-tasks:
- [ ] After Step 1 (image_desc): send `{ "step": "image_desc", "status": "done", "cost_so_far": X }`
- [ ] After Step 2 (vector_fetch): send `{ "step": "vector_fetch", "status": "done", "cost_so_far": X }`
- [ ] Before Step 3 starts: send `{ "step": "code_gen", "status": "in_progress", "cost_so_far": X }`
- [ ] After Step 3 (code_gen): send `{ "step": "code_gen", "status": "done", "cost_so_far": X }`
- [ ] After all steps: send `{ "step": "complete", "files": { ... }, "total_cost": X }`

---

## 🤖 RAG — AI & Vector Database Tasks

---

### RAG-01 · OpenAI API Client Setup
**What it is:** Configure the OpenAI Python client with the API key from config.
**Done when:** Both GPT-4o Vision calls and embedding calls work with the configured client.

Sub-tasks:
- [ ] Import `openai` and initialize with `OPENAI_API_KEY`
- [ ] Verify GPT-4o Vision access (send a test image)
- [ ] Verify embedding access (embed a test string)

---

### RAG-02 · Anthropic (Claude) API Client Setup
**What it is:** Configure the Anthropic Python client with the API key from config.
**Done when:** A test call to `claude-sonnet-4-20250514` returns a valid response.

Sub-tasks:
- [ ] Import `anthropic` and initialize with `ANTHROPIC_API_KEY`
- [ ] Send a test message and verify response
- [ ] Confirm token count fields are available in the response

---

### RAG-03 · Pinecone Vector Database Setup
**What it is:** Initialize the Pinecone index and create it if it doesn't exist.
**Why it matters:** The vector index must exist before any embeddings can be stored or queried. The index configuration (dimensions, metric) cannot be changed after creation.
**Done when:** The index `liquid-improvements` exists in Pinecone with 1,536 dimensions and cosine similarity metric.

Sub-tasks:
- [ ] Initialize Pinecone client with `PINECONE_API_KEY` and `PINECONE_ENV`
- [ ] Check if `PINECONE_INDEX_NAME` index exists; if not, create it with:
  - `dimension=1536` (matches `text-embedding-3-small` output size)
  - `metric="cosine"` (cosine similarity is best for semantic search)
- [ ] Test upsert: store one dummy vector and verify it can be retrieved

---

### RAG-04 · Vector Service — Embed and Store
**What it is:** Create `backend/services/vector_service.py` with the `embed_and_store()` function that converts diff text into a vector and stores it in Pinecone.
**Done when:** After calling `embed_and_store(diff_text, job_id, tags, improvement_notes)`, the record is retrievable from Pinecone.

Sub-tasks:
- [ ] Create async function `embed_text(text: str) -> list[float]`
  - Calls `openai.embeddings.create(model="text-embedding-3-small", input=text)`
  - Returns a list of 1,536 floats
  - Records token count for cost logging
- [ ] Create async function `embed_and_store(diff_text, job_id, tags, improvement_notes)`
  - Calls `embed_text(diff_text)`
  - Calls `pinecone_index.upsert([{ "id": uuid, "values": vector, "metadata": { "job_id", "tags", "improvement_notes", "diff_text" } }])`
- [ ] Write unit test with mocked OpenAI and Pinecone responses

---

### RAG-05 · Vector Service — Fetch Context
**What it is:** Create the `fetch_context()` function that queries Pinecone for similar past improvements and formats them as a string to inject into Claude's prompt.
**Done when:** Calling `fetch_context(description, tags)` returns a formatted string listing the top-3 most relevant past corrections.

Sub-tasks:
- [ ] Create async function `fetch_context(text: str, tags: list[str]) -> (str, int)`
  - Embeds `text` using `embed_text()`
  - Queries Pinecone with `top_k=3` and optional tag filter
  - Formats results as plain English: "Past correction: Changed height to min-height"
  - Returns `(context_string, input_tokens)`
- [ ] Handle the case where no past corrections exist (return an empty string)
- [ ] Write unit test with mock Pinecone responses

---

### RAG-06 · System Prompt File Management
**What it is:** Load and version the `shopify-liquid-master-prompt-v1_4.md` file correctly.
**Why it matters:** The system prompt is the set of rules Claude follows. It must be loaded from the file at startup (not hardcoded), and the correct version must be recorded with every job.
**Done when:** The system prompt loads from the versioned file name defined in `SYSTEM_PROMPT_VERSION` env variable.

Sub-tasks:
- [ ] On app startup, read the system prompt file: `prompts/shopify-liquid-master-prompt-{SYSTEM_PROMPT_VERSION}.md`
- [ ] Store it in memory (no need to read from disk on every request)
- [ ] Record `system_prompt_version` in the `jobs` table on every generation
- [ ] Write the full Shopify Liquid engineering rules into the prompt file (see Feature 14 in the Features doc)

---

## 🎨 F — Frontend Tasks

The frontend is a React + TypeScript single-page application built with Vite and styled with Tailwind CSS, laid out like VS Code.

---

### F-01 · Main IDE Layout (3-Panel Design)
**What it is:** Build the top-level page layout with three resizable side-by-side panels.
**Why it matters:** The entire IDE experience depends on this layout. All other components plug into it.
**Done when:** The page loads with three visible panels — left (chat), center (editor), right (preview) — and they fill the screen height without overflowing.

Sub-tasks:
- [ ] Create `src/App.tsx` as the root component (Vite entry point — already created by scaffold, just replace its contents)
- [ ] Build a flex-row layout with three panels
- [ ] Make panels resizable using a drag handle (or use a library like `react-resizable-panels`)
- [ ] Ensure the layout fills 100% of the viewport height
- [ ] Add the top header bar with app title, job label, and cost badge

---

### F-02 · Agent Chat Component
**What it is:** Build the left panel chat interface, including conversation bubbles and the text input.
**Done when:** Messages appear as speech bubbles, differentiated visually between agent (left, gray) and user (right, blue), with timestamps.

Sub-tasks:
- [ ] Create `src/components/AgentChat/AgentChat.tsx` — the parent container
- [ ] Create `src/components/AgentChat/MessageBubble.tsx` — renders one message bubble
  - Props: `{ role: "agent" | "user", content: string, timestamp: Date }`
  - Agent bubbles: left-aligned, gray background
  - User bubbles: right-aligned, blue background
- [ ] Create the text input bar at the bottom with a send button
- [ ] Auto-scroll to the bottom when new messages appear
- [ ] Make the input field disabled while `GENERATING` state is active

---

### F-03 · Image Upload Zone Component
**What it is:** Build the drag-and-drop image upload area that appears in the chat when the agent requests images.
**Done when:** Dragging an image file onto the zone or clicking "Browse" opens a file picker, and the selected image is displayed as a thumbnail in the chat.

Sub-tasks:
- [ ] Create `src/components/AgentChat/ImageUploadZone.tsx`
- [ ] Support drag-and-drop: show visual feedback when a file is dragged over the zone
- [ ] Support click-to-browse: clicking opens the system file picker
- [ ] Accept only PNG, JPG, WEBP file types
- [ ] Display a thumbnail preview of the selected image
- [ ] Show file name and file size below the thumbnail
- [ ] Call a provided `onFileSelected(file: File)` callback when a file is selected

---

### F-04 · Generation Progress Bar Component
**What it is:** A progress bar that appears in the chat during generation, showing which pipeline step is running and how far along it is.
**Done when:** The progress bar updates in real time (via WebSocket messages) and shows step names.

Sub-tasks:
- [ ] Create `src/components/AgentChat/ProgressBar.tsx`
- [ ] Props: `{ steps: Step[], currentStep: string, percentComplete: number }`
- [ ] Render a filled/unfilled progress bar
- [ ] Show the current step name and status (e.g. "Analyzing image... ✅", "Writing code... ⏳")
- [ ] Display the live cost ticker below the bar

---

### F-05 · Job History Sidebar Component
**What it is:** A collapsible panel on the left edge that lists past jobs with their cost and status.
**Done when:** Clicking a past job reloads its files and context, and the sidebar shows cost badges on each entry.

Sub-tasks:
- [ ] Create `src/components/AgentChat/JobHistory.tsx`
- [ ] Fetch job list from `GET /jobs` on page load
- [ ] Render each job as a clickable row with: label/tags, status indicator, and cost badge
- [ ] Make the sidebar collapsible (toggle open/closed with a button)
- [ ] On click: fetch job files and reload editor + preview

---

### F-06 · Agent State Machine Hook
**What it is:** Create a custom React hook that manages the agent's state (IDLE → WAITING_FOR_COMPONENT_IMAGE → WAITING_FOR_SECTION_IMAGE → WAITING_FOR_PROMPT → GENERATING → REVIEW_MODE).
**Done when:** The agent correctly sequences its messages and upload zones appear at the right times.

Sub-tasks:
- [ ] Create `src/hooks/useAgentState.ts`
- [ ] Define the state enum: `IDLE | WAITING_FOR_COMPONENT_IMAGE | WAITING_FOR_SECTION_IMAGE | WAITING_FOR_PROMPT | GENERATING | REVIEW_MODE | REGENERATING`
- [ ] Implement state transition functions: `handleComponentImageUploaded()`, `handleSectionImageUploaded()`, `handlePromptSubmitted()`, `handleGenerationComplete()`, `handleEditRequested()`
- [ ] On each state transition, add the appropriate agent message to the conversation
- [ ] Expose current state, transition functions, and conversation messages

---

### F-07 · Monaco Code Editor Component
**What it is:** Wrap the Monaco Editor library into a React component with file tab support.
**Done when:** Files open in tabs, syntax highlighting works for all four file types, and Ctrl+S triggers a save callback.

Sub-tasks:
- [ ] Create `src/components/CodeEditor/CodeEditor.tsx`
  - Integrate `@monaco-editor/react`
  - Accept `{ files: Record<string, string>, activeFile: string }` as props
  - Call `onFileChange(filename, newContent)` on every edit
  - Call `onSave(filename)` on Ctrl+S / Cmd+S
- [ ] Create `src/components/CodeEditor/FileTab.tsx` — one tab per open file
  - Show unsaved indicator (dot) when file has local changes
  - Call `onTabClick(filename)` to switch active file
  - Call `onTabClose(filename)` to close a tab
- [ ] Map file extensions to Monaco language IDs:
  - `.liquid` → `"html"` (closest available)
  - `.css` → `"css"`
  - `.js` → `"javascript"`
  - `.json` → `"json"`

---

### F-08 · File Explorer Component
**What it is:** A tree view of the generated files in the center panel.
**Done when:** Files are organized in folders (`sections/`, `assets/`, `schema/`, `meta/`) and clicking a file opens it in the editor.

Sub-tasks:
- [ ] Create `src/components/CodeEditor/FileExplorer.tsx`
- [ ] Group files by directory (parse the slash in filenames like `sections/hero.liquid`)
- [ ] Render each directory as a collapsible section
- [ ] Highlight the currently active file
- [ ] Call `onFileClick(filename)` when a file is clicked

---

### F-09 · Live Preview Pane Component
**What it is:** The right-panel iframe that renders the Liquid template with mock data.
**Done when:** On every save, the preview refreshes automatically with the latest code changes.

Sub-tasks:
- [ ] Create `src/components/Preview/PreviewPane.tsx`
- [ ] Create an `<iframe>` with `sandbox="allow-scripts"` attribute
- [ ] Create `src/components/Preview/ViewportSwitcher.tsx` with three buttons (Mobile/Tablet/Desktop)
  - Each button sets the iframe width to 375px / 768px / 1280px
- [ ] On every save event, regenerate the iframe `srcdoc`:
  1. Render `.liquid` content through LiquidJS with mock settings
  2. Wrap `.css` in `<style>` block
  3. Wrap `.js` in `<script>` block
  4. Combine into a full HTML page string
  5. Set as `iframe.srcdoc`
- [ ] Add a manual refresh button as a fallback

---

### F-10 · Mock Shopify Context Builder
**What it is:** A TypeScript module that reads `schema.json` and generates mock `section.settings` values for the live preview.
**Done when:** The preview correctly fills in Liquid variables with sensible placeholder values.

Sub-tasks:
- [ ] Create `src/components/Preview/MockContextBuilder.ts`
- [ ] Parse the `schema.json` content
- [ ] Map each setting `type` to a mock value (see the full mapping in Feature 5.2 of the Features doc)
- [ ] Return `{ section: { settings: { [key]: mockValue } } }` as the LiquidJS context object
- [ ] Write unit tests with a sample schema JSON

---

### F-11 · WebSocket Hook
**What it is:** A custom React hook that manages the WebSocket connection for live generation progress.
**Done when:** The hook connects, receives progress messages, and exposes them to components, and automatically reconnects if the connection drops.

Sub-tasks:
- [ ] Create `src/hooks/useWebSocket.ts`
- [ ] Connect to `ws://localhost:8000/ws/jobs/{job_id}/progress` when `job_id` is set
- [ ] Parse incoming JSON messages and expose them via `messages: WSMessage[]` state
- [ ] Expose `connectionStatus: "connecting" | "open" | "closed" | "error"`
- [ ] Close connection when the component unmounts or `job_id` changes
- [ ] Implement reconnect with exponential backoff (wait 1s, then 2s, then 4s...)

---

### F-12 · REST API Client
**What it is:** A centralized module for all REST API calls.
**Why it matters:** Every API call in one place means you only have one place to update if the base URL changes, and you can add global error handling in one place.
**Done when:** All components import API functions from `api.ts` and never call `fetch()` directly.

Sub-tasks:
- [ ] Create `src/lib/api.ts` with typed async functions for every endpoint:
  - `generateJob(formData: FormData) -> Promise<JobResponse>`
  - `getJobs() -> Promise<Job[]>`
  - `getJob(jobId: string) -> Promise<Job>`
  - `getJobFiles(jobId: string) -> Promise<Record<string, string>>`
  - `saveToModel(jobId: string, editedFiles: Record<string, string>) -> Promise<SaveResponse>`
  - `uploadZip(jobId: string, zipFile: File) -> Promise<SaveResponse>`
  - `getJobCost(jobId: string) -> Promise<CostBreakdown>`
  - `deleteJob(jobId: string) -> Promise<void>`
- [ ] Use `import.meta.env.VITE_API_BASE_URL` as the base URL (this is how Vite exposes env variables to the browser — never use `process.env` in Vite)
- [ ] Add global error handling that extracts the error message from `{ "error": "...", "detail": "..." }` responses

---

### F-13 · Cost Tracking UI Components
**What it is:** Build the cost badge and cost dashboard components.
**Done when:** The cost badge updates in real time during generation, and the expandable dashboard shows per-step breakdown.

Sub-tasks:
- [ ] Create `src/components/CostTracker/CostBadge.tsx` — inline `$X.XX` display in the top header
- [ ] Create `src/components/CostTracker/LiveCostTicker.tsx` — updates every time a WebSocket cost message arrives
- [ ] Create `src/components/CostTracker/CostDashboard.tsx` — expandable section in the right panel showing:
  - Job total cost and token count
  - Per-step breakdown table (step name, model, tokens, cost)
  - All-time total (fetched from `GET /cost/summary`)

---

### F-14 · TypeScript Type Definitions
**What it is:** A centralized file defining all shared TypeScript interfaces.
**Done when:** No TypeScript `any` types exist anywhere in the frontend codebase.

Sub-tasks:
- [ ] Create `src/types/index.ts` with interfaces for:
  - `Job` (all fields from the jobs table)
  - `CostLog` (all cost log fields)
  - `CostBreakdown` (job total + array of step costs)
  - `AgentState` (enum of all possible states)
  - `WSMessage` (WebSocket message shape)
  - `GeneratedFiles` (`Record<string, string>` alias with documentation)

---

### F-15 · Job Files State Management Hook
**What it is:** A hook that loads generated file contents into the editor when a job completes or is loaded from history.
**Done when:** When a generation completes (WebSocket `complete` message), files automatically populate the editor and the preview renders.

Sub-tasks:
- [ ] Create `src/hooks/useJobFiles.ts`
- [ ] Load files from the `complete` WebSocket message OR from `GET /jobs/{job_id}/files`
- [ ] Expose `files: Record<string, string>` and `setFileContent(filename, content)` to update files on edit
- [ ] Track `unsavedFiles: Set<string>` — add a file when it's edited, remove it on save
- [ ] Expose `saveToModel()` that calls the API with all current file contents

---

## ☁️ ST — Storage Tasks

---

### ST-01 · S3 Storage Service
**What it is:** Create `backend/services/storage_service.py` with functions for uploading and downloading files from S3/R2.
**Done when:** All four file operations (upload image, upload model ZIP, upload user ZIP, download any file) work correctly.

Sub-tasks:
- [ ] Initialize `boto3` S3 client with credentials from config
- [ ] Create async wrapper functions:
  - `upload_file(bucket, key, file_bytes, content_type) -> str` (returns the S3 key)
  - `download_file(bucket, key) -> bytes`
  - `delete_file(bucket, key)`
  - `file_exists(bucket, key) -> bool`
- [ ] Create helper functions using the correct key patterns:
  - `upload_component_image(job_id, ext, bytes)`
  - `upload_model_zip(job_id, bytes)` — must NEVER overwrite if exists
  - `upload_user_zip(job_id, bytes)` — always overwrites
  - `download_model_zip(job_id) -> bytes`
  - `download_user_zip(job_id) -> bytes`
- [ ] Enforce model ZIP immutability: check if `model_zip` already exists in S3 before upload; throw error if it does

---

### ST-02 · Cloudflare R2 Compatibility
**What it is:** Ensure the storage service works with Cloudflare R2 as a drop-in replacement for AWS S3.
**Why it matters:** R2 is cheaper than S3 for egress costs. Since R2 is S3-compatible, switching is a config change, not a code change.
**Done when:** Changing S3 credentials in `.env` to R2 credentials works without any code changes.

Sub-tasks:
- [ ] Configure `boto3` with `endpoint_url` parameter pointing to R2 endpoint
- [ ] Test upload and download with R2 credentials
- [ ] Document the R2 setup steps in README

---

## 🧪 TEST — Testing Tasks

---

### TEST-01 · Backend Unit Tests
**Done when:** All service functions have tests that run without real API calls (using mocks).

Sub-tasks:
- [ ] Test `cost_calculator.calculate_cost()` with known inputs
- [ ] Test `zip_handler.create_zip()` and `extract_zip()` (no mocks needed — pure Python)
- [ ] Test `diff_service.compute_diff()` with known before/after content
- [ ] Test `preview_context.generate_preview_context()` with a sample schema
- [ ] Mock OpenAI, Anthropic, and Pinecone clients for `image_description`, `code_generation`, and `vector_service` tests

---

### TEST-02 · Backend Integration Tests
**Done when:** The full generation pipeline can be tested end-to-end with real (but cheap test-sized) API calls.

Sub-tasks:
- [ ] Write a test that calls `POST /generate` with a tiny test image and simple prompt
- [ ] Verify the response contains all expected file types
- [ ] Verify a job row was created in the database
- [ ] Verify cost logs were recorded

---

### TEST-03 · Frontend Component Tests
**Done when:** Key components have unit tests that verify rendering and interaction.

Sub-tasks:
- [ ] Test `MessageBubble.tsx` renders agent vs. user styles correctly
- [ ] Test `FileExplorer.tsx` groups files by directory correctly
- [ ] Test `MockContextBuilder.ts` generates correct mock values for each setting type
- [ ] Test `useAgentState` hook transitions through states correctly

---

## ✅ Recommended Build Order

Follow this order to avoid blocking dependencies:

```
Phase 1 — Foundation (nothing works without these)
  S-01 → S-02 → S-03 → S-04 → S-05
  DB-01 → DB-02 → DB-03 → DB-04 → DB-05

Phase 2 — Backend Core Services
  B-01 (Cost Calculator)
  ST-01 (Storage Service)
  RAG-01 → RAG-02 → RAG-03 (API Clients + Vector DB)
  B-02 (Image Description Service)
  RAG-04 → RAG-05 (Vector Service)
  B-03 (Code Generation Service)
  B-04 (ZIP Handler)
  B-05 (Diff Service)
  B-06 (Preview Context Service)
  RAG-06 (System Prompt)

Phase 3 — Backend Routes
  WS-01 (WebSocket Manager)
  B-07 (Main Generate Route) ← requires all Phase 2 services
  B-08 (Save to Model Route)
  B-09 (Jobs Routes)
  B-10 (Cost Routes)
  B-11 (Upload Route)
  WS-02 (WebSocket Notifications)

Phase 4 — Frontend Core
  F-14 (TypeScript Types) ← define these first
  F-12 (API Client)
  F-11 (WebSocket Hook)
  F-01 (Main IDE Layout)
  F-06 (Agent State Machine)

Phase 5 — Frontend Components
  F-02 (Agent Chat)
  F-03 (Image Upload Zone)
  F-04 (Progress Bar)
  F-05 (Job History Sidebar)
  F-07 (Monaco Code Editor)
  F-08 (File Explorer)
  F-10 (Mock Context Builder)
  F-09 (Live Preview Pane)
  F-13 (Cost Tracking UI)
  F-15 (Job Files Hook)

Phase 6 — Testing & Polish
  TEST-01 → TEST-02 → TEST-03
  ST-02 (R2 Compatibility)
```

---

*Document version: 1.0 — Covers Shopify Liquid Generator v2.0 | Last updated: May 2026*
