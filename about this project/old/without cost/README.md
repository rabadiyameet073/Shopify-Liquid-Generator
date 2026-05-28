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
   │
   ├──► Step 2: Combine Inputs
   │         • Image description (from Step 1)
   │         • User prompt (from frontend)
   │         • System prompt (shopify-liquid-master-prompt MD file)
   │         • Vector embeddings (from past user uploads, if any)
   │
   ├──► Step 3: Claude / Codex API
   │         Generate: .liquid + .css + .js + schema JSON
   │
   ├──► Step 4: Package Output
   │         ZIP file (tagged + described) → return to frontend
   │
   └──► Step 5: Store Everything
         • Image, model ZIP, user-uploaded ZIP → File Storage DB
         • Tags, description, prompt, image ref → Metadata DB
         • Upload vs model diff → Vector DB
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

**Important behavior:**
- Download → Upload is the feedback loop. You download the model output, improve the files manually, then upload the better version.
- The improved upload is stored separately — it **never overwrites** the original model output.
- If you upload a second time, the new upload **overwrites your previous upload** only; model output stays untouched.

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
  │             (div structure, layout, colors, typography, content breakdown)
  │
  ├── Step 2 → Build model context
  │     context = {
  │       image_description,
  │       user_prompt,
  │       system_prompt   ← shopify-liquid-master-prompt-v1_4.md,
  │       vector_context  ← from Vector DB (if prior uploads exist for similar tasks)
  │     }
  │
  ├── Step 3 → Claude API / Codex API
  │     Input:  full context (above)
  │     Output: .liquid file(s)
  │             .css file
  │             .js file (only if JS is needed per section rules)
  │             schema JSON (if required)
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
  └── Return: confirmation + updated job metadata
```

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

### 3. Vector Database

| Field | Type | Description |
|-------|------|-------------|
| `job_id` | UUID | Reference to the job |
| `embedding` | Vector | Embedding of model output + user upload diff |
| `tags` | Array | Used for similarity search |
| `improvement_notes` | Text | What changed between model output and user upload |

**How the Vector DB improves generation:**
1. When a user uploads an improved ZIP, the system computes the diff
2. The diff is embedded and stored with tags
3. On future generation requests, similar past uploads are retrieved
4. Those embeddings are injected as context → model learns from past human corrections

---

## 🤖 AI Pipeline

### Model 1 — Image Description (ChatGPT / GPT-4o Vision)
- **Input:** Raw screenshot image
- **Output:** Detailed markdown file containing:
  - Visual layout breakdown (sections, divs, grid structure)
  - Content description (headings, text, CTAs, images)
  - Color, typography, spacing observations
  - Responsive behavior hints

### Model 2 — Code Generation (Claude or Codex)
- **Input:**
  1. Image description (from Model 1)
  2. User instructions (free-text from frontend)
  3. System prompt (`shopify-liquid-master-prompt-v1_4.md`) — contains all Shopify Liquid rules, schema standards, naming conventions
  4. Vector context (relevant past user corrections, if available)
- **Output:** Complete Shopify section files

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
│   │   └── upload.py                   # POST /jobs/{id}/upload
│   ├── services/
│   │   ├── image_description.py        # GPT-4o Vision call
│   │   ├── code_generation.py          # Claude / Codex call
│   │   ├── zip_handler.py              # ZIP create / extract
│   │   └── vector_service.py           # Embed + query vector DB
│   ├── models/
│   │   ├── job.py                      # DB model for jobs
│   │   └── metadata.py                 # DB model for metadata
│   ├── prompts/
│   │   └── shopify-liquid-master-prompt-v1_4.md   # System prompt
│   └── db.py                           # DB connection setup
│
├── frontend/
│   ├── index.html                      # Main single-page app
│   ├── style.css
│   └── app.js
│
├── .env.example
├── requirements.txt
├── alembic/                            # DB migrations
└── README.md
```

---

## 📝 Notes

- Each generation is fully isolated by `job_id` — no cross-contamination between jobs
- The system prompt MD file (`shopify-liquid-master-prompt-v1_4.md`) should be versioned — update the filename when you release a new version
- Vector DB improves over time: the more users upload corrected ZIPs, the better the model context becomes for similar future tasks
- With internet (default mode) — full AI pipeline runs; without internet — local server fallback (as noted on whiteboard)

---

*Last updated: May 2026 | Version 1.0*
