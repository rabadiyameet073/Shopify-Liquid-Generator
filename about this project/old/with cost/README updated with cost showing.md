# 🛍️ Shopify Liquid Generator — AI-Powered Theme Code Generator

> Upload a UI screenshot → Get production-ready Shopify Liquid, CSS, JS & Schema files instantly.

---

## 📌 Project Overview

This is a full-stack AI-powered web application that converts UI screenshots into complete, production-grade Shopify theme section files. The system uses a multi-step AI pipeline — image description, code generation via Claude/Codex, and vector-based learning from user feedback — to produce Shopify Liquid code that follows strict theme engineering standards.

---

## 🗂️ Table of Contents

- [System Architecture](#system-architecture)
- [Frontend](#frontend)
- [Backend](#backend)
- [Database](#database)
- [AI Pipeline](#ai-pipeline)
- [Storage Rules](#storage-rules)
- [Cost & Credit Tracking](#cost--credit-tracking)
- [API Endpoints](#api-endpoints)
- [Tech Stack](#tech-stack)
- [Environment Variables](#environment-variables)
- [Getting Started](#getting-started)
- [Project Folder Structure](#project-folder-structure)

---

## 🏗️ System Architecture

```
[ User ]
   │
   ▼
[ Frontend Web App ]
   │  ① Image upload
   │  ② User prompt / customization instructions
   │  ③ Generate button  →  Job ID assigned
   │
   ▼
[ FastAPI Backend ]
   │
   ├──► Step 1: ChatGPT API
   │         Image → Detailed MD Description
   │         (visual structure, divs, layout, content)
   │         ↳ [COST LOG] tokens used + cost recorded
   │
   ├──► Step 2: Combine Inputs
   │         • Image description (from Step 1)
   │         • User prompt (from frontend)
   │         • System prompt (shopify-liquid-master-prompt MD file)
   │         • Vector embeddings (from past user uploads, if any)
   │         ↳ [COST LOG] embedding tokens + cost recorded (if vector fetch needed)
   │
   ├──► Step 3: Claude / Codex API
   │         Generate: .liquid + .css + .js + schema JSON
   │         ↳ [COST LOG] input + output tokens + cost recorded separately
   │
   ├──► Step 4: Package Output
   │         ZIP file (tagged + described) → return to frontend
   │         ↳ [COST LOG] step marked complete, job total calculated
   │
   └──► Step 5: Store Everything
         • Image, model ZIP, user-uploaded ZIP → File Storage DB
         • Tags, description, prompt, image ref → Metadata DB
         • Upload vs model diff → Vector DB
         • Per-step cost log → Cost Log DB
```

---

## 🖥️ Frontend

### Page Layout (Single Web Page)

#### Section 1 — Image Upload
- Drag-and-drop image area
- Upload button to select file
- Accepts: PNG, JPG, WEBP

#### Section 2 — User Prompt & Generate
- **User Prompt Area** — free-text input for:
  - Extra customization instructions
  - Admin panel settings
  - Component-specific notes
- **Generate / Create Button** — triggers the full pipeline
- Each request is assigned a **unique Job ID** upon submission

#### Section 3 — History
Each history item displays:

| Field | Description |
|-------|-------------|
| Task name / Tag | Label for this generation job |
| ⬇️ Download button | Downloads the **model-generated ZIP** for this job |
| ⬆️ Upload button | Upload your **improved/modified ZIP** back into the system |
| 💰 Cost badge | Shows total USD cost for this job (e.g. `$0.24`) |

**Important behavior:**
- Download → Upload is the feedback loop. You download the model output, improve the files manually, then upload the better version.
- The improved upload is stored separately — it **never overwrites** the original model output.
- If you upload a second time, the new upload **overwrites your previous upload** only; model output stays untouched.

#### Section 4 — Cost & Credit Dashboard
A collapsible panel (or sidebar) that shows:
- **All-time total spend** across all API providers
- **Total tokens consumed** (broken down by model)
- **Average cost per job**
- **Live cost tracker** during active generation (updates every 2–3 seconds via polling)
- **Per-job cost history** with step-by-step breakdown on click

---

## ⚙️ Backend

Built with **FastAPI**.

### Request Flow

```
POST /generate
  │
  ├── Receive: image file + user_prompt
  ├── Assign: job_id (UUID)
  │
  ├── Step 1 → ChatGPT API
  │     Input:  raw image
  │     Output: image_description.md
  │     ↳ Log: { step: "image_desc", model: "gpt-4o", input_tokens, output_tokens, cost_usd }
  │
  ├── Step 2 → Build model context
  │     context = {
  │       image_description,
  │       user_prompt,
  │       system_prompt   ← shopify-liquid-master-prompt-v1_4.md,
  │       vector_context  ← from Vector DB (if prior uploads exist for similar tasks)
  │     }
  │     ↳ Log: { step: "vector_fetch", model: "text-embedding-3-small", input_tokens, cost_usd }
  │
  ├── Step 3 → Claude API / Codex API
  │     Input:  full context (above)
  │     Output: .liquid + .css + .js + schema JSON
  │     ↳ Log: { step: "code_gen", model: "claude-sonnet-*", input_tokens, output_tokens, cost_usd }
  │
  ├── Step 4 → Create ZIP
  │     ZIP contents:
  │       /sections/section-name.liquid
  │       /assets/section-name.css
  │       /assets/section-name.js      ← only if needed
  │       /schema/section-name.json    ← only if needed
  │       /meta/tags.json
  │       /meta/description.md
  │
  ├── Step 5 → Store to DB
  │     • Save image to file storage (key: job_id)
  │     • Save model ZIP to file storage (key: job_id)
  │     • Save metadata (tags, description, prompt) to metadata DB
  │     • Save per-step cost log to cost_log DB
  │     • Update job total_cost_usd in metadata
  │
  └── Return ZIP to frontend
```

### Upload Endpoint

```
POST /upload/{job_id}
  │
  ├── Receive: improved ZIP file
  ├── Store: user_upload_zip (separate from model_zip, same job_id)
  ├── Extract files from ZIP
  ├── Embed diff (uploaded vs model output) → Vector DB
  │   ↳ Log: { step: "diff_embed", model: "text-embedding-3-small", input_tokens, cost_usd }
  └── Return: confirmation + updated job metadata
```

### Cost Calculation Utility

```python
# services/cost_calculator.py

PRICING = {
    "gpt-4o": {
        "input":  0.0025 / 1000,   # $ per token (as of May 2026 — update as needed)
        "output": 0.010  / 1000,
    },
    "claude-sonnet-4-20250514": {
        "input":  0.003  / 1000,
        "output": 0.015  / 1000,
    },
    "text-embedding-3-small": {
        "input":  0.00002 / 1000,
        "output": 0.0,
    },
}

def calculate_cost(model: str, input_tokens: int, output_tokens: int = 0) -> float:
    rates = PRICING.get(model, {"input": 0, "output": 0})
    return round(
        (input_tokens * rates["input"]) + (output_tokens * rates["output"]),
        6
    )
```

> ⚠️ Always update `PRICING` when API providers change their rates. Keep this as a single source of truth.

---

## 🗄️ Database

### 1. File Storage (Primary Key: `job_id`)

| Field | Type | Description |
|-------|------|-------------|
| `job_id` | UUID (PK) | Unique identifier per generation task |
| `image` | File/Blob | Original uploaded screenshot |
| `model_zip` | File/Blob | ZIP generated by the AI model — **never overwritten** |
| `user_zip` | File/Blob | ZIP uploaded by user — **overwritten on re-upload** |
| `created_at` | Timestamp | Job creation time |
| `updated_at` | Timestamp | Last upload time |

### 2. Metadata Store (Primary Key: `job_id`)

| Field | Type | Description |
|-------|------|-------------|
| `job_id` | UUID (PK) | Links to file storage |
| `tags` | Array[String] | Tags for this task (e.g. hero, product-card) |
| `description` | Text | Auto-generated description of the task |
| `user_prompt` | Text | The prompt the user submitted |
| `image_description` | Text | MD file output from ChatGPT image analysis |
| `status` | Enum | `pending`, `processing`, `done`, `failed` |
| `total_cost_usd` | Float | Sum of all step costs for this job |
| `total_tokens` | Integer | Sum of all tokens used across all steps |

### 3. Vector Database

| Field | Type | Description |
|-------|------|-------------|
| `job_id` | UUID | Reference to the job |
| `embedding` | Vector | Embedding of model output + user upload diff |
| `tags` | Array | Used for similarity search |
| `improvement_notes` | Text | What changed between model output and user upload |

### 4. Cost Log (Primary Key: `log_id`) ← NEW

| Field | Type | Description |
|-------|------|-------------|
| `log_id` | UUID (PK) | Unique log entry |
| `job_id` | UUID (FK) | Links to the job |
| `step` | Enum | `image_desc`, `vector_fetch`, `code_gen`, `diff_embed` |
| `model` | String | API model used (e.g. `gpt-4o`, `claude-sonnet-4-20250514`) |
| `input_tokens` | Integer | Input token count from API response |
| `output_tokens` | Integer | Output token count from API response (0 for embeddings) |
| `cost_usd` | Float | Calculated cost in USD |
| `recorded_at` | Timestamp | When this step completed |

**How cost is recorded:**
Every API call in the pipeline returns a `usage` object. Log it immediately after each call:

```python
# Example — after Claude API call
usage = response.usage
cost = calculate_cost(
    model="claude-sonnet-4-20250514",
    input_tokens=usage.input_tokens,
    output_tokens=usage.output_tokens,
)
await db.cost_log.insert({
    "job_id": job_id,
    "step": "code_gen",
    "model": "claude-sonnet-4-20250514",
    "input_tokens": usage.input_tokens,
    "output_tokens": usage.output_tokens,
    "cost_usd": cost,
})
```

---

## 🤖 AI Pipeline

### Model 1 — Image Description (ChatGPT / GPT-4o Vision)
- **Input:** Raw screenshot image
- **Output:** Detailed markdown file containing:
  - Visual layout breakdown (sections, divs, grid structure)
  - Content description (headings, text, CTAs, images)
  - Color, typography, spacing observations
  - Responsive behavior hints
- **Typical cost:** ~$0.04–0.06 per image (varies with image size)

### Model 2 — Code Generation (Claude or Codex)
- **Input:**
  1. Image description (from Model 1)
  2. User instructions (free-text from frontend)
  3. System prompt (`shopify-liquid-master-prompt-v1_4.md`) — contains all Shopify Liquid rules, schema standards, naming conventions
  4. Vector context (relevant past user corrections, if available)
- **Output:** Complete Shopify section files
- **Typical cost:** ~$0.08–0.18 per generation (input + output tokens)

### System Prompt (`shopify-liquid-master-prompt-v1_4.md`)
This MD file acts as the engineering rulebook passed to the AI. It enforces:
- No `<h1>` tags inside sections
- No `letter-spacing` or fixed `height`
- Spacing in multiples of 8px only
- No `color_scheme` in schema
- Schema settings grouped component by component
- JS files only created when genuinely required
- Production-grade accessibility and SEO standards

---

## 📦 Storage Rules

| Scenario | Model Output ZIP | User Upload ZIP |
|----------|-----------------|-----------------|
| First generation | Saved | Not present yet |
| User uploads first time | Unchanged ✅ | Saved |
| User uploads second time | Unchanged ✅ | Overwritten with new upload |
| Re-generation (new job) | New ZIP saved | Not affected |

> ⚠️ The model output ZIP is **immutable** after creation. Only the user-uploaded ZIP can be replaced.

---

## 💰 Cost & Credit Tracking

The system tracks token usage and USD cost for every API call made during the pipeline — in real time, per job, and cumulatively across all time.

### What is tracked

| Step | API Called | Tokens Tracked |
|------|-----------|----------------|
| Image description | GPT-4o Vision | Input (image + prompt) + Output |
| Vector context fetch | OpenAI Embeddings | Input only |
| Code generation | Claude / Codex | Input + Output (billed separately — output costs more) |
| Diff embedding (on upload) | OpenAI Embeddings | Input only |

> Output tokens from code generation are the most expensive part of the pipeline (~3–5× the cost of input tokens). Monitoring these separately helps identify expensive jobs.

### Live tracking during generation

While a job is processing, the frontend polls `GET /jobs/{job_id}/cost` every 2–3 seconds and updates the cost display in real time. Each completed step shows its token count and cost immediately; in-progress steps show estimated values based on average past jobs.

### Cost dashboard (frontend)

The Cost & Credit panel in the UI shows:

**All-time summary cards:**
- Total USD spent across all jobs
- Total tokens consumed (all APIs combined)
- Number of jobs run
- Average cost per job

**API breakdown:**
- Spend and tokens split by provider: GPT-4o Vision / Claude / Embeddings
- Input vs output token split (since rates differ)

**Per-job history:**
- Each history entry shows its total job cost
- Click any job to expand a step-by-step breakdown

### Cost API endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/cost/summary` | All-time totals grouped by API provider and token type |
| `GET` | `/cost/jobs` | Per-job cost list (job_id, tag, total_cost_usd, total_tokens) |
| `GET` | `/jobs/{job_id}/cost` | Full step-by-step cost breakdown for one job |

### Example response — `/jobs/{job_id}/cost`

```json
{
  "job_id": "a3f2e1...",
  "total_cost_usd": 0.243,
  "total_tokens": 7412,
  "steps": [
    {
      "step": "image_desc",
      "model": "gpt-4o",
      "input_tokens": 2841,
      "output_tokens": 512,
      "cost_usd": 0.0122
    },
    {
      "step": "vector_fetch",
      "model": "text-embedding-3-small",
      "input_tokens": 420,
      "output_tokens": 0,
      "cost_usd": 0.000008
    },
    {
      "step": "code_gen",
      "model": "claude-sonnet-4-20250514",
      "input_tokens": 3201,
      "output_tokens": 438,
      "cost_usd": 0.0162
    }
  ]
}
```

### Pricing notes

- Pricing rates are stored in `services/cost_calculator.py` as a single `PRICING` dict — update this whenever providers change rates.
- Costs are stored in USD with 6 decimal places to avoid rounding errors on small token counts.
- The system does **not** enforce a budget limit by default — add a `MAX_COST_PER_JOB` env variable if you want to abort expensive jobs mid-pipeline.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/generate` | Upload image + prompt → receive Job ID + ZIP |
| `GET` | `/jobs` | List all jobs (history) |
| `GET` | `/jobs/{job_id}` | Get job details + status |
| `GET` | `/jobs/{job_id}/download/model` | Download model-generated ZIP |
| `GET` | `/jobs/{job_id}/download/upload` | Download user-uploaded ZIP |
| `POST` | `/jobs/{job_id}/upload` | Upload improved ZIP for a job |
| `DELETE` | `/jobs/{job_id}` | Delete a job and all its files |
| `GET` | `/cost/summary` | All-time cost summary by API and token type |
| `GET` | `/cost/jobs` | Per-job cost list |
| `GET` | `/jobs/{job_id}/cost` | Step-by-step cost breakdown for one job |

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML / CSS / JS (or React) |
| Backend | Python — FastAPI |
| Image Analysis | OpenAI GPT-4o Vision API |
| Code Generation | Anthropic Claude API or OpenAI Codex API |
| Vector Database | Pinecone / Weaviate / pgvector |
| File Storage | AWS S3 / Cloudflare R2 / local filesystem |
| Metadata Database | PostgreSQL / SQLite |
| Cost Log Database | PostgreSQL (same instance, separate table) |
| ZIP Handling | Python `zipfile` module |
| Embeddings | OpenAI Embeddings API (`text-embedding-3-small`) |

---

## 🔐 Environment Variables

```env
# OpenAI (for image description + embeddings)
OPENAI_API_KEY=sk-...

# Anthropic Claude (for code generation)
ANTHROPIC_API_KEY=sk-ant-...

# Vector DB (example: Pinecone)
PINECONE_API_KEY=...
PINECONE_ENV=us-east-1

# File Storage
S3_BUCKET_NAME=shopify-liquid-generator
S3_REGION=ap-south-1
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/liquid_gen

# App
SECRET_KEY=your-secret-key
MAX_FILE_SIZE_MB=10

# Cost Tracking
ENABLE_COST_TRACKING=true           # set false to skip cost logging (e.g. local dev)
MAX_COST_PER_JOB_USD=2.00          # optional: abort job if estimated cost exceeds this
COST_ALERT_THRESHOLD_USD=10.00     # optional: send alert when all-time spend crosses this
```

---

## 🚀 Getting Started

```bash
# 1. Clone the repo
git clone https://github.com/your-username/shopify-liquid-generator.git
cd shopify-liquid-generator

# 2. Install backend dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# → fill in your API keys

# 4. Run database migrations
alembic upgrade head

# 5. Start the backend
uvicorn main:app --reload --port 8000

# 6. Open frontend
open frontend/index.html
# or serve with any static server
```

---

## 📁 Project Folder Structure

```
shopify-liquid-generator/
│
├── backend/
│   ├── main.py                         # FastAPI app entry point
│   ├── routes/
│   │   ├── generate.py                 # POST /generate
│   │   ├── jobs.py                     # GET /jobs, GET /jobs/{id}
│   │   ├── upload.py                   # POST /jobs/{id}/upload
│   │   └── cost.py                     # GET /cost/summary, GET /cost/jobs, GET /jobs/{id}/cost
│   ├── services/
│   │   ├── image_description.py        # GPT-4o Vision call
│   │   ├── code_generation.py          # Claude / Codex call
│   │   ├── zip_handler.py              # ZIP create / extract
│   │   ├── vector_service.py           # Embed + query vector DB
│   │   └── cost_calculator.py          # Token → USD pricing logic (PRICING dict lives here)
│   ├── models/
│   │   ├── job.py                      # DB model for jobs
│   │   ├── metadata.py                 # DB model for metadata
│   │   └── cost_log.py                 # DB model for per-step cost entries
│   ├── prompts/
│   │   └── shopify-liquid-master-prompt-v1_4.md   # System prompt
│   └── db.py                           # DB connection setup
│
├── frontend/
│   ├── index.html                      # Main single-page app
│   ├── style.css
│   └── app.js
│       └── components/
│           └── cost-tracker.js         # Cost & Credit dashboard panel + live polling
│
├── .env.example
├── requirements.txt
├── alembic/                            # DB migrations
│   └── versions/
│       └── 002_add_cost_log_table.py   # Migration for cost_log table
└── README.md
```

---

## 📝 Notes

- Each generation is fully isolated by `job_id` — no cross-contamination between jobs
- The system prompt MD file (`shopify-liquid-master-prompt-v1_4.md`) should be versioned — update the filename when you release a new version
- Vector DB improves over time: the more users upload corrected ZIPs, the better the model context becomes for similar future tasks
- Cost tracking adds negligible overhead — each log entry is a single lightweight DB insert after an API call that already took 1–10 seconds
- With internet (default mode) — full AI pipeline runs; without internet — local server fallback (as noted on whiteboard)

---

*Last updated: May 2026 | Version 1.1 — added Cost & Credit Tracking*
