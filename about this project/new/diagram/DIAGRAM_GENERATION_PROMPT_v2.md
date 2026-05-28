# 🗺️ Diagram Generation Prompt — Shopify Liquid Generator v2.0

> Use this prompt with any AI diagram tool (ChatGPT, Claude, Eraser.io, Whimsical AI, Miro AI, Lucidchart AI) to generate the full system architecture diagram. A Mermaid version is also included at the bottom for code-based tools.

### Repository Context

This prompt belongs to the active docs set in the `new/` folder of this repository. When referencing related artifacts, use these repo-specific paths:

- `new/README_v2.md` — primary project overview
- `new/diagram/DIAGRAM_GENERATION_PROMPT_v2.md` — this prompt
- `new/system prompt/shopify-liquid-master-prompt-v2.0-description-based.md` — code generation system prompt
- `new/system prompt/shopify-image-to-description-prompt-v1.0.md` — image analysis prompt
- `old/` — archived earlier versions and cost/no-cost variants

When adapting the diagram for this repo, preserve the `new/` vs `old/` split and point system-prompt arrows at the versioned prompt file under `new/system prompt/`.

---

## 🔥 THE PROMPT (Copy everything between the lines)

---

Create a detailed, professional, full-system architecture and flow diagram for the following AI-powered web application. The diagram should be clean, color-coded by layer, and include every component, sub-component, state, and data flow described below. Make it readable at A3/poster size with a clear legend.

---

### APPLICATION NAME
**Shopify Liquid Generator v2.0** — A VS Code–style AI-powered IDE that converts UI screenshots into production-ready Shopify theme section files (.liquid, .css, .js, schema.json) via a structured agent conversation, live code editor, and continuous vector-based model improvement.

---

### DIAGRAM STRUCTURE
Use a **top-to-bottom layered / swimlane layout** with these 5 layers:

```
TOP     →  Layer 1: FRONTEND IDE (3 panels)
            Layer 2: REAL-TIME COMMUNICATION (WebSocket)
MIDDLE  →  Layer 3: BACKEND / FastAPI (routes + services)
            Layer 4: AI MODELS (external APIs)
BOTTOM  →  Layer 5: DATABASES (4 stores)
```

Use **distinct colors** for each layer. Suggested palette:
- Layer 1 — Frontend: **Blue (#3B82F6)**
- Layer 2 — WebSocket/Real-time: **Cyan (#06B6D4)**
- Layer 3 — Backend: **Orange (#F97316)**
- Layer 4 — AI Models: **Purple (#8B5CF6)**
- Layer 5 — Databases: **Green (#10B981)**
- Feedback loop arrows: **Red/Teal dashed (#EF4444)**
- Cost tracking annotations: **Yellow (#EAB308)**

---

### LAYER 1 — FRONTEND IDE (color: Blue)

The frontend is a **single-page IDE with 3 resizable panels** side by side. Show all three panels clearly as sub-boxes within the Frontend layer.

#### LEFT PANEL — Agent Chat
Show these elements stacked vertically inside this panel:
- **Job History Sidebar** (collapsible) — list of past jobs, each with: Tag | Status badge | Cost badge ($0.24)
- **Conversation Thread** — alternating agent/user chat bubbles
- **Agent State Indicator** — shows current state from: `IDLE → WAITING_FOR_COMPONENT_IMAGE → WAITING_FOR_SECTION_IMAGE → WAITING_FOR_PROMPT → GENERATING → REVIEW_MODE`
- **Component Image Upload Zone** — drag-and-drop, activated by agent in state 1
- **Full-Section Image Upload Zone** — secondary upload, activated by agent in state 2 (shows note: *"Required for accurate layout width and container context"*)
- **Generation Progress Bar** — shown during GENERATING state, with % and current step label
- **Live Cost Ticker** — USD counter updating in real time during generation (e.g. `$0.013... $0.024...`)
- **Text Input Bar** — free-text user input at bottom of panel

#### CENTER PANEL — File Explorer + Code Editor
Show these elements:
- **File Explorer / Tree** (top half of panel):
  ```
  sections/
    └ hero-section.liquid  ← active
  assets/
    ├ hero-section.css
    └ hero-section.js
  schema/
    └ hero-section.json
  meta/
    ├ tags.json
    └ description.md
  ```
- **File Tabs** — open files shown as tabs; unsaved files show a dot indicator
- **Monaco Code Editor** (bottom half) — VS Code–engine editor with:
  - Syntax highlighting (Liquid, CSS, JS, JSON)
  - Auto-complete for Shopify Liquid tags
  - Inline error highlighting for malformed JSON schema
  - Ctrl+S triggers save + preview refresh

#### RIGHT PANEL — Live Preview + Controls
Show these elements:
- **Preview iframe** — sandboxed render of .liquid + .css + .js using LiquidJS + mock Shopify context (generated from schema.json)
- **Viewport Switcher** — three buttons: `[Mobile 375px]` `[Tablet 768px]` `[Desktop 1280px]`
- **Save to Model button** 💾 — primary CTA (green), visible in REVIEW_MODE
- **Cost Summary** — `Token cost: $0.24 | Tokens used: 7,412`
- **Refresh button** — manual preview reload

---

### LAYER 2 — REAL-TIME COMMUNICATION (color: Cyan)

Show a **WebSocket channel** as a horizontal band between the Frontend and Backend layers.

**WebSocket endpoint:** `WS /ws/jobs/{job_id}/progress`

Show the stream of messages flowing from Backend → Frontend during generation:
```
{ step: "image_desc",   status: "done",        cost_so_far: $0.012 }
{ step: "vector_fetch", status: "done",        cost_so_far: $0.013 }
{ step: "code_gen",     status: "in_progress", cost_so_far: $0.013 }
{ step: "code_gen",     status: "done",        cost_so_far: $0.029 }
{ step: "complete",     files: {...},           total_cost:  $0.029 }
```

Label the arrow from Backend → Frontend as:
**"Progress events + cost updates + final file payload"**

Label the arrow from Frontend → Backend as:
**"REST: POST /generate | POST /save-to-model | POST /upload"**

---

### LAYER 3 — BACKEND / FastAPI (color: Orange)

Show the backend as a box containing two main flows and a set of shared services.

#### FLOW A — Generation Pipeline (triggered by POST /generate)

Show as a numbered vertical sequence with arrows between each step:

```
Step 0 → Receive: component_image + section_image (optional) + user_prompt
         Assign: job_id (UUID)
         Set status: PROCESSING
         ↳ Emit WS: { step: "start" }
         
Step 1 → image_description.py
         Send component_image + section_image → GPT-4o Vision API
         Receive: image_description.md
         (layout, div hierarchy, colors, typography, responsive hints)
         ↳ COST LOG: { step: "image_desc", model: "gpt-4o",
                       input_tokens, output_tokens, cost_usd }
         ↳ Emit WS: { step: "image_desc", status: "done", cost_so_far }

Step 2 → vector_service.py
         Embed: tags + image description summary
         Query Vector DB: top-3 most similar past improvement diffs
         Receive: vector_context string
         ↳ COST LOG: { step: "vector_fetch", model: "text-embedding-3-small",
                       input_tokens, cost_usd }
         ↳ Emit WS: { step: "vector_fetch", status: "done", cost_so_far }

Step 3 → code_generation.py — Context Builder
         Combine:
           • image_description (from Step 1)
           • section_image_description (from Step 1, if provided)
           • user_prompt (from request)
           • system_prompt ← shopify-liquid-master-prompt-v2.0-description-based.md
           • vector_context (from Step 2)
         Send full context → Claude API (claude-sonnet-4-20250514)
         Receive: .liquid + .css + .js + schema.json
         ↳ COST LOG: { step: "code_gen", model: "claude-sonnet-4-20250514",
                       input_tokens, output_tokens, cost_usd }
         ↳ Emit WS: { step: "code_gen", status: "done", cost_so_far }

Step 4 → zip_handler.py
         Package into ZIP:
           /sections/section-name.liquid
           /assets/section-name.css
           /assets/section-name.js      (only if needed)
           /schema/section-name.json    (only if needed)
           /meta/tags.json
           /meta/description.md

Step 5 → DB Writes (parallel):
         • Save component_image + section_image → S3 File Storage
         • Save model_zip → S3 File Storage (IMMUTABLE — mark with 🔒)
         • Write jobs row (tags, description, status: DONE, total_cost_usd)
         • Write cost_log rows (one per step)
         ↳ Emit WS: { step: "complete", files: { all file contents }, total_cost }

Return → ZIP + file contents → Frontend
```

#### FLOW B — Save to Model (triggered by POST /jobs/{job_id}/save-to-model)

Show as a separate vertical sequence:

```
Step 1 → Receive: { edited_files: { filename: content } }

Step 2 → diff_service.py
         Fetch original model_zip from S3
         Compute diff: edited_files vs model_zip contents
         Extract improvement notes from diff

Step 3 → vector_service.py
         Embed diff text → text-embedding-3-small
         ↳ COST LOG: { step: "diff_embed", model: "text-embedding-3-small",
                       input_tokens, cost_usd }

Step 4 → Store to Vector DB:
         { job_id, embedding, tags, improvement_notes, diff_text,
           system_prompt_version }

Step 5 → Save edited_files as user_zip → S3 File Storage
         (overwrites previous user_zip only — model_zip untouched)

Return → { status: "saved", improvement_summary }
```

#### FLOW C — Upload Improved ZIP (triggered by POST /jobs/{job_id}/upload)

Show as a third shorter sequence (same outcome as Flow B but via external ZIP upload instead of in-editor):

```
Step 1 → Receive: ZIP file (externally edited)
Step 2 → Store as user_zip in S3 (overwrites previous user_zip)
Step 3 → Extract files → diff_service.py → compute diff
Step 4 → embed diff → Vector DB (same as Flow B Steps 3–4)
Return → { confirmation + updated job metadata }
```

#### SHARED SERVICES BOX
Show these as a horizontal row of service boxes inside the Backend layer:
- `cost_calculator.py` — PRICING dict, calculate_cost() — single source of truth
- `preview_context.py` — schema.json → mock Shopify data for preview
- `diff_service.py` — server-side file diff computation
- `zip_handler.py` — ZIP create / extract
- `config.py` — env variable loading

---

### LAYER 4 — AI MODELS (color: Purple)

Show three external API service boxes:

**Model A — GPT-4o Vision (OpenAI)**
- Input: component screenshot + optional full-section screenshot
- Output: structured markdown (div hierarchy, layout, colors, typography)
- Typical cost: $0.04–0.08 per job
- Connected to: Backend Step 1

**Model B — Claude (Anthropic)**
- Model: `claude-sonnet-4-20250514`
- Input: image description + section description + user prompt + system prompt + vector context
- Output: .liquid + .css + .js + schema.json
- Typical cost: $0.08–0.18 per job (output tokens dominate)
- Connected to: Backend Step 3

**Model C — OpenAI Embeddings**
- Model: `text-embedding-3-small`
- Input: query text (context build) OR diff text (save-to-model)
- Output: 1536-dimension vector
- Typical cost: <$0.001 per call
- Connected to: Backend Step 2 (vector fetch) and Flow B Step 3 (diff embed)

---

### LAYER 5 — DATABASES (color: Green)

Show four database boxes side by side at the bottom, all connected by **job_id** as the shared key. Draw a horizontal dashed line labeled "job_id links all stores" across the top of all four database boxes.

**DB 1 — File Storage (AWS S3 / Cloudflare R2)**
Fields:
```
jobs/{job_id}/component_image.{ext}   ← original screenshot
jobs/{job_id}/section_image.{ext}     ← full-section screenshot (optional)
jobs/{job_id}/model_zip.zip           ← 🔒 IMMUTABLE — never overwritten
jobs/{job_id}/user_zip.zip            ← overwritten on re-save/re-upload
```
Show a **🔒 lock icon** and red label on `model_zip` field.

**DB 2 — Metadata Database (PostgreSQL — jobs table)**
Fields:
```
job_id (PK)
tags (TEXT[])
description (TEXT)
user_prompt (TEXT)
image_description (TEXT)
section_image_provided (BOOLEAN)
status (ENUM: pending/processing/done/failed)
total_cost_usd (NUMERIC 6dp)
total_tokens (INTEGER)
system_prompt_version (VARCHAR)
created_at, updated_at (TIMESTAMP)
```

**DB 3 — Vector Database (Pinecone / pgvector)**
Collection: `liquid_improvements`
Fields:
```
id (UUID)
job_id (UUID)
embedding (VECTOR 1536)
tags (TEXT[])
improvement_notes (TEXT)
diff_text (TEXT)
system_prompt_version (VARCHAR)
created_at (TIMESTAMP)
```
Show annotation: *"Queried at generation time for top-3 similar past corrections"*

**DB 4 — Cost Log (PostgreSQL — cost_logs table)**
Fields:
```
log_id (UUID PK)
job_id (UUID FK)
step (ENUM: image_desc / vector_fetch / code_gen / diff_embed)
model (VARCHAR: gpt-4o / claude-sonnet-4-20250514 / text-embedding-3-small)
input_tokens (INTEGER)
output_tokens (INTEGER)
cost_usd (NUMERIC 6dp)
recorded_at (TIMESTAMP)
```
Show annotation: *"One row written immediately after every API call"*

---

### ALL DATA FLOWS TO SHOW AS LABELED ARROWS

#### Primary Generation Flow (solid arrows)
1. User (via Left Panel) uploads component image → Left Panel chat → `POST /generate` → Backend Step 0
2. User (via Left Panel) uploads full-section image → Backend Step 0 (optional, labeled "layout context")
3. User types prompt + clicks Generate → `POST /generate`
4. Backend Step 1 → GPT-4o Vision → returns `image_description.md`
5. Backend Step 2 → OpenAI Embeddings (query) → Vector DB → returns `vector_context`
6. Backend Step 3 → Claude API → returns `.liquid + .css + .js + schema.json`
7. Backend Step 4 → zip_handler → creates ZIP
8. Backend Step 5 → saves `component_image + section_image` → S3 File Storage
9. Backend Step 5 → saves `model_zip (🔒 IMMUTABLE)` → S3 File Storage
10. Backend Step 5 → writes `jobs row + cost_log rows` → PostgreSQL
11. Backend → WebSocket stream → Frontend Left Panel (progress events + cost updates)
12. Backend → returns file contents → Frontend (via WS `complete` event)
13. Frontend → populates Center Panel File Explorer + Code Editor with generated files
14. Frontend → populates Right Panel Preview iframe via LiquidJS renderer

#### Edit & Preview Flow (solid arrows, different weight)
15. User edits code in Monaco Editor (Center Panel) → Ctrl+S
16. Monaco Editor save event → `preview_context.py` (mock context from schema.json) → LiquidJS renderer → updates Right Panel iframe
17. Viewport Switcher click → resizes preview iframe width only

#### Save to Model Flow — PRIMARY FEEDBACK LOOP (dashed teal/red arrows, prominent)
18. User clicks **Save to Model** (Right Panel) → `POST /jobs/{job_id}/save-to-model`
19. Backend `diff_service.py` → fetches `model_zip` from S3 → computes diff with edited files
20. Backend → OpenAI Embeddings (diff text) → generates 1536-dim vector
21. Backend → stores `{embedding, tags, improvement_notes, diff_text}` → **Vector DB**
22. Backend → saves `user_zip` → S3 File Storage (separate from model_zip)
23. **FEEDBACK LOOP ARROW** (dashed red): Vector DB → Backend Step 2 (future jobs) → labeled: *"Past human corrections injected as context into next generation"*

#### External Upload Flow (dashed orange arrows)
24. User downloads model ZIP (via Job History in Left Panel) → edits externally → `POST /jobs/{job_id}/upload`
25. Same outcome as Save to Model: user_zip saved, diff embedded to Vector DB

#### Cost Tracking Flow (yellow annotated arrows on every API call)
26. After every API call (Steps 1, 2, 3 in generation + Step 3 in save-to-model) → `cost_calculator.py` → immediate write → Cost Log DB
27. Cost Log DB → `GET /jobs/{job_id}/cost` → Frontend Cost Summary in Right Panel
28. All-time cost summary → `GET /cost/summary` → Cost Dashboard (Left Panel, expandable)

---

### AGENT STATE MACHINE — SHOW AS A SMALL INSET DIAGRAM

Show a state diagram in a corner of the Frontend panel or as an inset:

```
[IDLE]
  │ new job started
  ▼
[WAITING_FOR_COMPONENT_IMAGE]
  │ component image uploaded
  ▼
[WAITING_FOR_SECTION_IMAGE]
  │ section image uploaded OR "Skip" clicked
  ▼
[WAITING_FOR_PROMPT]
  │ user submits prompt
  ▼
[GENERATING]  ←─── real-time WS events feed progress bar
  │ WS complete event received
  ▼
[REVIEW_MODE]
  ├── user edits code → stays in REVIEW_MODE
  ├── user clicks Save to Model → POST /save-to-model → stays in REVIEW_MODE
  ├── user types new instruction → transitions to
  └──► [REGENERATING] → back to GENERATING
```

---

### MOCK SHOPIFY CONTEXT — SHOW AS A SMALL CALLOUT BOX

Show near the Preview Panel with an arrow from `schema.json → MockContextBuilder → LiquidJS iframe`:

```
Schema type     →  Mock value used in preview
──────────────────────────────────────────────
text            →  "Sample heading text"
richtext        →  <p>Sample paragraph</p>
image_picker    →  placeholder image 300×200
color           →  #000000
range           →  midpoint of min-max
checkbox        →  true
select          →  first option value
url             →  #
```

---

### COST TRACKING — SHOW AS YELLOW ANNOTATION BADGES ON EVERY API CALL

On each arrow that goes to an AI Model, show a small yellow badge with:
- Arrow to GPT-4o: `💰 image_desc | input+output tokens | ~$0.04–0.08`
- Arrow to Claude: `💰 code_gen | input+output tokens | ~$0.08–0.18`
- Arrow to Embeddings (query): `💰 vector_fetch | input tokens only | ~$0.00001`
- Arrow to Embeddings (diff): `💰 diff_embed | input tokens only | ~$0.00001`

Show that all four yellow badges have an arrow pointing to **Cost Log DB** labeled: *"Written immediately after each API response"*

---

### STORAGE RULES — SHOW AS A CALLOUT / NOTE BOX

Place near the File Storage DB:

```
┌─────────────────────────────────────────────────────────┐
│  STORAGE IMMUTABILITY RULES                             │
│                                                         │
│  model_zip    🔒  Created once. NEVER overwritten.      │
│                   Audit record of AI output.            │
│                                                         │
│  user_zip     🔄  Overwritten on each Save/Upload.      │
│                   Previous user_zip is replaced.        │
│                                                         │
│  model_zip and user_zip are ALWAYS separate fields.     │
│  User actions can NEVER touch model_zip.                │
└─────────────────────────────────────────────────────────┘
```

---

### SYSTEM PROMPT INJECTION — SHOW AS A SPECIAL ARROW

Show `shopify-liquid-master-prompt-v2.0-description-based.md` as a document icon inside the Backend layer, with a labeled arrow pointing into the Context Builder (Step 3):

Label: *"Engineering rulebook: no h1, spacing ×8px, no color_scheme, no fixed height, JS only when needed, semantic HTML"*

---

### API ENDPOINTS REFERENCE — SHOW AS A SMALL TABLE IN THE BACKEND AREA

```
METHOD  ENDPOINT                              FLOW
──────────────────────────────────────────────────────────
POST    /generate                             Generation Flow
GET     /jobs                                 History fetch
GET     /jobs/{job_id}                        Job detail
GET     /jobs/{job_id}/files                  Populate editor
GET     /jobs/{job_id}/download/model         Download model ZIP
GET     /jobs/{job_id}/download/user          Download user ZIP
POST    /jobs/{job_id}/save-to-model          Save to Model flow
POST    /jobs/{job_id}/upload                 External ZIP upload
DELETE  /jobs/{job_id}                        Delete job
GET     /cost/summary                         All-time cost stats
GET     /cost/jobs                            Per-job cost list
GET     /jobs/{job_id}/cost                   Step cost breakdown
WS      /ws/jobs/{job_id}/progress            Live progress stream
```

---

### DIAGRAM STYLE REQUIREMENTS

- Use a layered swimlane layout — 5 horizontal layers top to bottom
- Color-code every layer per the palette above
- All arrows must have direction (arrowheads) and labels describing what data flows
- The **Save to Model → Vector DB → next generation** feedback loop must be the most visually prominent element — use a thick dashed arrow in a contrasting color (red or teal) with the label: *"Continuous model improvement via human corrections"*
- The **🔒 IMMUTABLE model_zip** must be visually distinct — use a lock icon and a red border on that field
- Show **job_id** as a key icon that appears in all 4 databases, with a connecting dashed horizontal line labeled "shared primary key"
- Cost log arrows in yellow on every AI API call
- Agent state machine as a small inset diagram in the Frontend panel
- Mock Shopify context as a callout near the preview pane
- System prompt MD file as a document icon with an arrow into the context builder
- Include a **legend** in the bottom right corner:
  - Layer colors (blue/cyan/orange/purple/green)
  - Solid arrow = primary data flow
  - Dashed teal arrow = feedback / learning loop
  - Dashed orange arrow = external upload path
  - Yellow badge = cost tracking event
  - 🔒 = immutable storage field
- Make readable at A3 / poster size (suggest 4000×3000px minimum for raster, or vector SVG)

---

### MERMAID VERSION (for code-based tools)

```mermaid
flowchart TD

  subgraph FRONTEND["🖥️ FRONTEND IDE (React + TypeScript)"]
    direction LR

    subgraph LEFT["LEFT PANEL — Agent Chat"]
      HISTORY[Job History\nTask | Status | Cost Badge]
      CHAT[Conversation Thread\nAgent ↔ User bubbles]
      STATE[Agent State\nIDLE→IMG1→IMG2→PROMPT→GENERATING→REVIEW]
      IMG1[Component Image\nUpload Zone 📸]
      IMG2[Full-Section Image\nUpload Zone 🖼️\nnote: layout context]
      PROGRESS[Generation Progress Bar\nStep label + % complete]
      TICKER[Live Cost Ticker 💰\n$0.013... $0.024...]
      INPUT[Text Input Bar]
    end

    subgraph CENTER["CENTER PANEL — File Explorer + Monaco Editor"]
      TREE[File Explorer Tree\nsections/ assets/ schema/ meta/]
      TABS[File Tabs\ndot = unsaved changes]
      MONACO[Monaco Code Editor\nLiquid · CSS · JS · JSON\nCtrl+S → save + refresh]
    end

    subgraph RIGHT["RIGHT PANEL — Live Preview"]
      IFRAME[Preview iframe\nLiquidJS + Mock Context]
      VIEWPORT[Viewport Switcher\nMobile 375 · Tablet 768 · Desktop 1280]
      SAVEBTN[💾 Save to Model button]
      COSTSUMMARY[Cost Summary\n$0.24 · 7,412 tokens]
    end
  end

  subgraph WS_LAYER["🔵 WEBSOCKET — WS /ws/jobs/{job_id}/progress"]
    WS[Real-time stream\nstep · status · cost_so_far\nfinal: files payload]
  end

  subgraph BACKEND["⚙️ BACKEND — FastAPI (Python, async)"]
    direction TB

    subgraph FLOW_A["FLOW A — Generation Pipeline (POST /generate)"]
      S0[Step 0\nReceive images + prompt\nAssign job_id UUID]
      S1[Step 1 — image_description.py\nSend images → GPT-4o Vision\nReceive image_description.md]
      S2[Step 2 — vector_service.py\nEmbed query → search Vector DB\nReceive vector_context top-3]
      S3[Step 3 — code_generation.py\nContext Builder:\nimage_desc + section_desc +\nuser_prompt + system_prompt +\nvector_context → Claude API\nReceive .liquid .css .js schema.json]
      S4[Step 4 — zip_handler.py\nPackage files into ZIP]
      S5[Step 5 — DB Writes\nS3 images + model_zip 🔒\nPostgres jobs row\ncost_log rows]
      SYSPROMPT[📄 shopify-liquid-master-prompt-v2.0-description-based.md\nEngineering rulebook for Claude]
    end

    subgraph FLOW_B["FLOW B — Save to Model (POST /jobs/{id}/save-to-model)"]
      B1[Receive edited_files\nfrom frontend]
      B2[diff_service.py\nFetch model_zip from S3\nCompute diff]
      B3[vector_service.py\nEmbed diff text\ntext-embedding-3-small]
      B4[Store to Vector DB\nembedding + tags +\nimprovement_notes +\nsystem_prompt_version]
      B5[Save user_zip to S3\noverwrites previous user_zip only]
    end

    subgraph FLOW_C["FLOW C — External Upload (POST /jobs/{id}/upload)"]
      C1[Receive ZIP file\nexternal edit]
      C2[Store user_zip S3\ndiff_service → embed → Vector DB]
    end

    subgraph SERVICES["SHARED SERVICES"]
      COST_CALC[cost_calculator.py\nPRICING dict\ncalculate_cost]
      PREVIEW_CTX[preview_context.py\nschema.json →\nmock Shopify data]
      DIFF_SVC[diff_service.py\nserver-side diff only]
    end
  end

  subgraph AI_MODELS["🤖 AI MODELS (External APIs)"]
    GPT4O[GPT-4o Vision\nOpenAI\nimage → markdown desc\n~$0.04-0.08/job]
    CLAUDE[Claude Sonnet\nAnthropic\nclaude-sonnet-4-20250514\nfull context → code files\n~$0.08-0.18/job]
    EMBED[text-embedding-3-small\nOpenAI Embeddings\ntext → 1536-dim vector\n<$0.001/call]
  end

  subgraph DATABASES["🗄️ DATABASES — all keyed by job_id"]
    direction LR

    S3[(🗃️ File Storage\nAWS S3 / Cloudflare R2\n─────────────────\ncomponent_image\nsection_image\nmodel_zip 🔒 IMMUTABLE\nuser_zip 🔄 overwritable)]

    PG_JOBS[(🐘 Metadata DB\nPostgreSQL — jobs table\n─────────────────\njob_id PK\ntags · description\nuser_prompt\nimage_description\nsection_image_provided\nstatus ENUM\ntotal_cost_usd\ntotal_tokens\nsystem_prompt_version)]

    VDB[(🧠 Vector DB\nPinecone / pgvector\nliquid_improvements\n─────────────────\nembedding VECTOR 1536\ntags · improvement_notes\ndiff_text\nsystem_prompt_version)]

    PG_COST[(💰 Cost Log DB\nPostgreSQL — cost_logs\n─────────────────\nlog_id PK\njob_id FK\nstep ENUM\nmodel\ninput_tokens\noutput_tokens\ncost_usd 6dp\nrecorded_at)]
  end

  %% ── GENERATION FLOW ARROWS ──────────────────────────────────────
  IMG1 -->|component image| S0
  IMG2 -->|section image - layout context| S0
  INPUT -->|user_prompt + Generate click| S0
  S0 --> S1
  S1 -->|images| GPT4O
  GPT4O -->|image_description.md| S1
  S1 --> S2
  S2 -->|query embedding| EMBED
  VDB -->|top-3 similar corrections = vector_context| S2
  S2 --> S3
  SYSPROMPT -->|engineering rulebook| S3
  S3 -->|full context bundle| CLAUDE
  CLAUDE -->|.liquid .css .js schema.json| S3
  S3 --> S4
  S4 --> S5
  S5 -->|component_image + section_image| S3_STORE(S3)
  S5 -->|model_zip 🔒| S3_STORE
  S5 -->|jobs row + cost_log rows| PG_JOBS
  S5 -->|cost_log rows| PG_COST

  %% ── WEBSOCKET FLOW ──────────────────────────────────────────────
  S1 -.->|step done + cost| WS
  S2 -.->|step done + cost| WS
  S3 -.->|step done + cost| WS
  S5 -.->|complete + files payload| WS
  WS -->|progress + file contents| PROGRESS
  WS -->|cost updates| TICKER
  WS -->|file contents on complete| TREE
  WS -->|file contents on complete| MONACO

  %% ── EDITOR → PREVIEW FLOW ───────────────────────────────────────
  MONACO -->|Ctrl+S save event| PREVIEW_CTX
  PREVIEW_CTX -->|mock data from schema.json| IFRAME
  VIEWPORT -->|resize width| IFRAME

  %% ── SAVE TO MODEL FLOW (dashed teal = feedback loop) ────────────
  SAVEBTN -.->|POST /save-to-model\nedited file contents| B1
  B1 --> B2
  B2 -->|model_zip fetch| S3
  B2 --> B3
  B3 -->|diff text| EMBED
  EMBED -->|1536-dim vector| B4
  B4 ==>|embedding + improvement_notes| VDB
  B5 -->|user_zip overwrite| S3

  %% ── FEEDBACK LOOP (thick red dashed) ────────────────────────────
  VDB ===>|"🔁 CONTINUOUS LEARNING\nPast human corrections\ninjected into next generation"| S2

  %% ── EXTERNAL UPLOAD FLOW ────────────────────────────────────────
  HISTORY -->|download model ZIP| S3
  C1 --> C2
  C2 -.->|user_zip + diff embed| VDB

  %% ── COST TRACKING (yellow badges on every API call) ─────────────
  GPT4O -.->|"💰 image_desc cost log"| PG_COST
  CLAUDE -.->|"💰 code_gen cost log"| PG_COST
  EMBED -.->|"💰 vector_fetch / diff_embed cost log"| PG_COST
  PG_COST -->|GET /jobs/{id}/cost| COSTSUMMARY

  %% ── STYLE ────────────────────────────────────────────────────────
  classDef frontend fill:#3B82F6,color:#fff,stroke:#1D4ED8
  classDef websocket fill:#06B6D4,color:#fff,stroke:#0891B2
  classDef backend fill:#F97316,color:#fff,stroke:#EA580C
  classDef aimodel fill:#8B5CF6,color:#fff,stroke:#7C3AED
  classDef database fill:#10B981,color:#fff,stroke:#059669
  classDef immutable fill:#EF4444,color:#fff,stroke:#DC2626
  classDef costnode fill:#EAB308,color:#000,stroke:#CA8A04

  class LEFT,CENTER,RIGHT,HISTORY,CHAT,STATE,IMG1,IMG2,PROGRESS,TICKER,INPUT,TREE,TABS,MONACO,IFRAME,VIEWPORT,SAVEBTN,COSTSUMMARY frontend
  class WS,WS_LAYER websocket
  class S0,S1,S2,S3,S4,S5,B1,B2,B3,B4,B5,C1,C2,SYSPROMPT,SERVICES,COST_CALC,PREVIEW_CTX,DIFF_SVC backend
  class GPT4O,CLAUDE,EMBED aimodel
  class PG_JOBS,VDB,S3 database
  class PG_COST costnode
```

---

### ADDITIONAL NOTES FOR THE DIAGRAM TOOL

- The **most important visual emphasis** in the entire diagram is the **feedback loop**: `Save to Model → diff_service → embed → Vector DB → injected into next generation`. This is the system's core self-improvement mechanism. Use the thickest, most visually prominent arrow for this path.
- The **🔒 IMMUTABLE model_zip** is the second most important callout. The audit integrity of the system depends on this field never being touched. Use a red border, lock icon, and explicit "NEVER OVERWRITTEN" label.
- The **three ways a user can trigger Vector DB training** should be visually clear:
  1. In-editor edit → Save to Model button
  2. Download model ZIP → edit externally → Upload ZIP button
  3. (Both paths converge at: diff_service → embed → Vector DB)
- The **WebSocket channel** is what makes the UI feel live. Show it as a distinct communication layer, not just a regular API call.
- **Two image inputs** to GPT-4o should be clearly labeled: `component_image` (the isolated UI element) and `section_image` (full-width layout context for accurate CSS grid/flex generation). The section image is optional but recommended.

---

*Prompt version: 2.0 | Matches README v2.0 | May 2026*
