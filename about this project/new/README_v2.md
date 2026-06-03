# 🛍️ Shopify Liquid Generator
### AI-Powered Theme Code Generator — v2.0

> Upload a UI screenshot, chat with the agent, get production-ready Shopify Liquid, CSS, JS & Schema files — then edit, preview, and save to continuously improve the model.

---

## 📌 Project Overview

Shopify Liquid Generator is a full-stack AI-powered IDE that converts UI screenshots into complete, production-grade Shopify theme section files. The interface mirrors a VS Code–style split-panel editor: a left-side **AI Agent Chat** drives the generation workflow through a structured conversation, while the right-side **File Explorer + Code Editor** displays and allows direct editing of generated files. A live **Preview Pane** reflects every code change in real time. A **Save to Model** button closes the feedback loop — persisting user edits into the vector database to continuously improve future generations.

The system runs a multi-step AI pipeline orchestrated with LangChain: any visual LLM (such as GPT-4o Vision or Google Gemini 1.5 Flash/Pro) describes the uploaded screenshot, a generation model (such as Anthropic Claude, Google Gemini 1.5 Pro, or OpenAI GPT-4o) generates the Shopify Liquid files, and an embedding model (OpenAI or Google GenAI Embeddings) powers the vector learning layer. This allows the system to swap any API at any time according to configuration. Every API call is cost-tracked in real time, per step, per job.

---

## 🗂️ Table of Contents

1. [System Architecture](#1-system-architecture)
2. [IDE Layout & UI Design](#2-ide-layout--ui-design)
3. [Agent Conversation Flow](#3-agent-conversation-flow)
4. [Code Editor & Live Preview](#4-code-editor--live-preview)
5. [Save to Model — Feedback Loop](#5-save-to-model--feedback-loop)
6. [Backend & Request Flow](#6-backend--request-flow)
7. [AI Pipeline](#7-ai-pipeline)
8. [Database Design](#8-database-design)
9. [Cost & Credit Tracking](#9-cost--credit-tracking)
10. [Storage Rules](#10-storage-rules)
11. [API Endpoints](#11-api-endpoints)
12. [Tech Stack](#12-tech-stack)
13. [Environment Variables](#13-environment-variables)
14. [Getting Started](#14-getting-started)
15. [Project Folder Structure](#15-project-folder-structure)
16. [Engineering Standards & Rules](#16-engineering-standards--rules)

---

## 1. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        BROWSER (IDE)                            │
│                                                                 │
│  ┌──────────────────┐   ┌─────────────────┐  ┌──────────────┐  │
│  │  LEFT PANEL      │   │  CENTER PANEL   │  │ RIGHT PANEL  │  │
│  │  Agent Chat      │   │  Code Editor    │  │  Live        │  │
│  │  + Image Upload  │◄──┤  (Monaco/CM)    │──►  Preview     │  │
│  │  + History       │   │  File Explorer  │  │  iframe      │  │
│  └────────┬─────────┘   └────────┬────────┘  └──────────────┘  │
│           │                      │                              │
└───────────┼──────────────────────┼──────────────────────────────┘
            │  WebSocket / REST    │  Code change events
            ▼                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                        FastAPI BACKEND                          │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   AI PIPELINE                           │   │
│  │                                                         │   │
│  │  Step 1 ──► GPT-4o Vision                               │   │
│  │              Image → Markdown Description               │   │
│  │              ↳ Cost Log: image_desc step                │   │
│  │                                                         │   │
│  │  Step 2 ──► Context Builder                             │   │
│  │              image_desc + user_prompt + system_prompt   │   │
│  │              + vector_context (from past corrections)   │   │
│  │              ↳ Cost Log: vector_fetch step              │   │
│  │                                                         │   │
│  │  Step 3 ──► Claude API (claude-sonnet-4-20250514)       │   │
│  │              → .liquid + .css + .js + schema.json       │   │
│  │              ↳ Cost Log: code_gen step                  │   │
│  │                                                         │   │
│  │  Step 4 ──► ZIP Package + DB Write                      │   │
│  │              ↳ Cost Log: job total calculated           │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────────┐ │
│  │ File Storage │  │  Metadata DB │  │  Vector DB            │ │
│  │  (S3 / R2)   │  │  (Postgres)  │  │  (Pinecone/pgvector)  │ │
│  └──────────────┘  └──────────────┘  └───────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow Summary

| Step | Trigger | Input | Output |
|------|---------|-------|--------|
| Agent prompts for image | Job start | — | Chat message to user |
| Image description | Image uploaded | Screenshot PNG/JPG | `image_description.md` |
| Vector context fetch | Context build | Tags + description | Similar past corrections |
| Code generation | Context ready | Full context bundle | `.liquid`, `.css`, `.js`, `schema.json` |
| Preview render | Files generated | Generated files | Live iframe render |
| User edits code | Manual edit | Keystrokes in editor | Updated preview |
| Save to Model | Button click | Edited files + original | Diff embedded to Vector DB |

---

## 2. IDE Layout & UI Design

The application is a **single-page IDE** modelled after VS Code. It is divided into three resizable panels.

```
┌──────────────────────────────────────────────────────────────────────────┐
│  🛍️ Shopify Liquid Generator          [Job: hero-section-001]  [$0.24]  │
│  ──────────────────────────────────────────────────────────────────────  │
│  ┌──────────────────┬──────────────────────────┬───────────────────────┐ │
│  │  AGENT CHAT  🤖  │  FILE EXPLORER  📁        │  LIVE PREVIEW  👁     │ │
│  │                  │  ┌──────────────────────┐ │                       │ │
│  │  ● Agent:        │  │ sections/            │ │  ┌─────────────────┐  │ │
│  │    "Please       │  │  └ hero-section.     │ │  │                 │  │ │
│  │    upload a      │  │      liquid  ←active │ │  │  [Rendered      │  │ │
│  │    screenshot of │  │ assets/              │ │  │   Shopify       │  │ │
│  │    the section   │  │  ├ hero-section.css  │ │  │   Preview]      │  │ │
│  │    you want to   │  │  └ hero-section.js   │ │  │                 │  │ │
│  │    build."       │  │ schema/              │ │  └─────────────────┘  │ │
│  │                  │  │  └ hero-section.json │ │                       │ │
│  │  ● User:         │  │ meta/                │ │  [Mobile] [Tablet]    │ │
│  │    [image.png]   │  │  ├ tags.json         │ │  [Desktop]            │ │
│  │    "Make it dark │  │  └ description.md    │ │                       │ │
│  │    themed with   │  └──────────────────────┘ │  ─────────────────    │ │
│  │    a CTA button" │                            │                       │ │
│  │                  │  CODE EDITOR               │  [Save to Model 💾]   │ │
│  │  ● Agent:        │  ┌──────────────────────┐ │                       │ │
│  │    "Generating   │  │ 1  <div class="hero" │ │  Token cost: $0.24    │ │
│  │    your section  │  │ 2    {{ section.     │ │  Tokens used: 7,412   │ │
│  │    now..."       │  │ 3      settings.     │ │                       │ │
│  │                  │  │ 4      heading }}    │ │                       │ │
│  │  [💬 Type here]  │  │ 5  </div>            │ │                       │ │
│  │                  │  └──────────────────────┘ │                       │ │
│  └──────────────────┴──────────────────────────┴───────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┘
```

### Panel Breakdown

#### Left Panel — Agent Chat

| Element | Description |
|---------|-------------|
| Conversation thread | Full back-and-forth between agent and user, rendered as chat bubbles |
| Image upload drop zone | Drag-and-drop area inside the chat — activated when agent requests it |
| Full-section image upload | Secondary upload request for full-width layout context |
| Text input bar | Free-text input for user replies and instructions |
| Job history sidebar | Collapsible list of all previous jobs with cost badge and status |
| Cost badge | Live USD cost ticker for the current job |

#### Center Panel — File Explorer + Code Editor

| Element | Description |
|---------|-------------|
| File tree | Collapsible directory view of all generated files in the ZIP |
| Active file tab | Currently open file with syntax highlighting |
| Code editor | Monaco Editor (same engine as VS Code) — fully editable |
| Language detection | Auto-detects Liquid, CSS, JS, JSON |
| Unsaved indicator | Dot indicator on tab when file has unsaved local changes |

#### Right Panel — Live Preview

| Element | Description |
|---------|-------------|
| Preview iframe | Renders the current `.liquid` + `.css` + `.js` in a sandboxed iframe |
| Viewport switcher | Mobile (375px), Tablet (768px), Desktop (1280px) |
| Save to Model button | Saves edited files as a training record into the Vector DB |
| Cost summary | Token count and USD cost for this job |
| Refresh button | Manual preview refresh (auto-refresh happens on every save) |

---

## 3. Agent Conversation Flow

The left-panel chat is driven by a structured agent. The agent does **not** simply wait for a file upload — it guides the user step by step.

### Full Conversation Sequence

```
┌─────────────────────────────────────────────────────────────────┐
│  AGENT FLOW                                                     │
│                                                                 │
│  STEP 0 — Welcome                                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Agent: "Hi! I'm your Shopify Liquid Generator. To get    │  │
│  │  started, please upload a screenshot of the UI section   │  │
│  │  you'd like me to build."                                │  │
│  └──────────────────────────────────────────────────────────┘  │
│           │                                                     │
│           ▼  User uploads component image                       │
│                                                                 │
│  STEP 1 — Full Section Context Request                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Agent: "Thanks! I can see this is a product card         │  │
│  │  component. To understand the full layout width and      │  │
│  │  spacing context, could you also upload a screenshot     │  │
│  │  of the entire page section this component lives in?"   │  │
│  │                                                          │  │
│  │  [This full-section screenshot is required to accurately │  │
│  │   determine how much horizontal space the component      │  │
│  │   occupies and what its container constraints are.]      │  │
│  └──────────────────────────────────────────────────────────┘  │
│           │                                                     │
│           ▼  User uploads full-section image (or skips)         │
│                                                                 │
│  STEP 2 — Customization Prompt                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Agent: "Great! Now tell me any specific requirements:    │  │
│  │  • Color scheme preferences?                             │  │
│  │  • Admin panel settings you need?                        │  │
│  │  • Any animations or interactive behavior?               │  │
│  │  • Fonts or brand guidelines?                            │  │
│  └──────────────────────────────────────────────────────────┘  │
│           │                                                     │
│           ▼  User types customization instructions              │
│                                                                 │
│  STEP 3 — Generation                                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Agent: "Generating your Shopify section now...           │  │
│  │  [▓▓▓▓▓▓░░░░] 60%   Analyzing layout...                 │  │
│  │  [▓▓▓▓▓▓▓▓░░] 80%   Writing Liquid template...          │  │
│  │  [▓▓▓▓▓▓▓▓▓▓] 100%  Done! ✅                            │  │
│  │  Cost for this job: $0.24 (7,412 tokens)"               │  │
│  └──────────────────────────────────────────────────────────┘  │
│           │                                                     │
│           ▼  Files appear in center panel, preview loads        │
│                                                                 │
│  STEP 4 — Review & Edit Loop                                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Agent: "Here are your generated files. You can:          │  │
│  │  ✏️  Edit any file directly in the code editor           │  │
│  │  👁  See changes live in the preview pane               │  │
│  │  💾  Click 'Save to Model' to train on your edits       │  │
│  │  💬  Type here if you want me to regenerate or adjust"  │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Agent State Machine

```
[IDLE] ──► [WAITING_FOR_COMPONENT_IMAGE] ──► [WAITING_FOR_SECTION_IMAGE]
    ──► [WAITING_FOR_PROMPT] ──► [GENERATING] ──► [REVIEW_MODE]
    ──► [REGENERATING] ──► [REVIEW_MODE]
```

| State | Agent Action | User Action Expected |
|-------|-------------|----------------------|
| `IDLE` | Welcome message | Start new job |
| `WAITING_FOR_COMPONENT_IMAGE` | Request component screenshot | Upload PNG/JPG/WEBP |
| `WAITING_FOR_SECTION_IMAGE` | Request full-section screenshot | Upload or click "Skip" |
| `WAITING_FOR_PROMPT` | Ask for customization details | Type instructions |
| `GENERATING` | Show progress + live cost ticker | Wait |
| `REVIEW_MODE` | Show edit/save options | Edit code, save, or re-prompt |
| `REGENERATING` | Re-run pipeline with updated instructions | Wait |

### Why Two Images Are Required

The **component image** shows the isolated UI element (card, hero block, nav, etc.). The **full-section image** provides the container context — full width, gutter spacing, column count, sibling elements — which is essential to generate accurate CSS grid/flexbox rules and match real Shopify layout constraints.

```
Component Image Only:              Full Section Image:
┌────────────┐                     ┌─────────────────────────────────┐
│  [Card UI] │                     │  [  Card  ] [  Card  ] [  Card  ]│
└────────────┘                     │         (3-column grid)          │
  → Width unknown                  │   max-width: 1280px container    │
  → No column context              └─────────────────────────────────┘
                                     → Generates accurate grid layout
```

---

## 4. Code Editor & Live Preview

### Code Editor (Center Panel)

The center panel uses **Monaco Editor** (the engine behind VS Code).

**Features:**
- Syntax highlighting for Liquid, CSS, JavaScript, JSON
- Auto-complete for Shopify Liquid tags (`{% schema %}`, `{% stylesheet %}`, etc.)
- Inline error highlighting for malformed JSON schema
- Tab management — open multiple files simultaneously
- Unsaved change indicator (dot on tab) — tracks which files have been locally modified
- Ctrl+S / Cmd+S shortcut — saves and triggers preview refresh

**File tree behavior:**
- Tree is populated from the generated ZIP contents on job completion
- Clicking a file opens it in the editor as a new tab
- Modified files are tracked in component state until "Save to Model" is clicked

### Live Preview (Right Panel)

The preview iframe renders a sandboxed HTML page that:
1. Injects the `.css` file as a `<style>` block
2. Injects the `.js` file as a `<script>` block
3. Renders the `.liquid` template with a mock Shopify context (placeholder `section.settings` values populated from the `schema.json`)

**Preview update triggers:**
- Auto-refresh on every Ctrl+S save in the editor
- Manual refresh via the Refresh button
- Viewport toggle (mobile/tablet/desktop) re-renders the same content at different widths

**Mock Shopify context:**
Since Liquid requires a Shopify runtime to render, the preview uses a lightweight client-side Liquid renderer (e.g., `liquidjs`) with mock data auto-generated from the `schema.json` settings. Each schema setting maps to a sensible default:

| Schema Type | Mock Value |
|-------------|-----------|
| `text` | "Sample heading text" |
| `richtext` | `<p>Sample paragraph content</p>` |
| `image_picker` | Placeholder image (300×200) |
| `color` | `#000000` |
| `range` | Midpoint of min–max |
| `checkbox` | `true` |
| `select` | First option value |
| `url` | `#` |

---

## 5. Save to Model — Feedback Loop

The **Save to Model** button is the core continuous-learning mechanism. It is visible in the right panel after any job reaches `REVIEW_MODE`.

### What It Does

```
User edits code in editor
         │
         ▼
[Save to Model] clicked
         │
         ▼
Frontend sends: { job_id, edited_files: { filename: content } }
         │
         ▼
Backend: POST /jobs/{job_id}/save-to-model
         │
         ├── Compute diff: edited_files vs original model_zip files
         │
         ├── Extract improvement signal:
         │     • Which files changed
         │     • What patterns were added/removed
         │     • Schema settings modified
         │
         ├── Embed the diff text → Vector DB
         │   embedding = OpenAI text-embedding-3-small(diff_text)
         │   store: { job_id, embedding, tags, improvement_notes }
         │
         ├── Save edited files as user_zip in File Storage
         │
         └── Return: { status: "saved", improvement_summary }
```

### How It Improves Future Generations

On the next job that has similar tags (e.g., `hero`, `product-card`), Step 2 of the pipeline fetches the top-K most similar past diffs from the Vector DB and injects them as context into Claude's prompt:

```
"Based on past human corrections for similar sections, here are known improvements:
  - Correction 1: Added section padding variable to schema instead of hardcoding
  - Correction 2: Replaced fixed height with min-height for responsive behavior
  - Correction 3: Used CSS custom properties for color instead of inline values"
```

This means the model gets better over time with zero manual retraining.

### Save to Model vs Download/Upload

| Action | Where files go | Triggers embedding | Use case |
|--------|---------------|-------------------|----------|
| Save to Model (in-editor) | `user_zip` in File Storage + Vector DB | ✅ Yes | Quick in-IDE edits you want to train on |
| Download → edit externally → Upload | `user_zip` in File Storage + Vector DB | ✅ Yes | Deep edits done outside the browser |
| Ctrl+S in editor only | Browser memory only | ❌ No | Temporary local edits / preview testing |

---

## 6. Backend & Request Flow

Built with **FastAPI**. Async throughout.

### POST /generate — Full Pipeline

```
POST /generate
  │
  ├── Receive: component_image, section_image (optional), user_prompt
  ├── Assign: job_id (UUID)
  ├── Set status: PROCESSING
  │
  ├── Step 1 → GPT-4o Vision API
  │     Input:  component_image + (section_image if provided)
  │     Output: image_description.md
  │             (div structure, layout, colors, typography, responsive hints)
  │     ↳ Cost Log: { step: "image_desc", model: "gpt-4o",
  │                   input_tokens, output_tokens, cost_usd }
  │
  ├── Step 2 → Vector Context Fetch
  │     Input:  tags + image description summary
  │     Query:  top-3 most similar past improvement diffs
  │     Output: vector_context string (injected into Step 3 prompt)
  │     ↳ Cost Log: { step: "vector_fetch", model: "text-embedding-3-small",
  │                   input_tokens, cost_usd }
  │
  ├── Step 3 → Claude API (claude-sonnet-4-20250514)
  │     Input:  {
  │               image_description,
  │               section_image_description (if provided),
  │               user_prompt,
  │               system_prompt ← shopify-liquid-master-prompt-v1_4.md,
  │               vector_context ← from Step 2
  │             }
  │     Output: .liquid, .css, .js (optional), schema.json (optional)
  │     ↳ Cost Log: { step: "code_gen", model: "claude-sonnet-4-20250514",
  │                   input_tokens, output_tokens, cost_usd }
  │
  ├── Step 4 → Create ZIP
  │     /sections/section-name.liquid
  │     /assets/section-name.css
  │     /assets/section-name.js        ← only if JS is genuinely needed
  │     /schema/section-name.json      ← only if schema is required
  │     /meta/tags.json
  │     /meta/description.md
  │
  ├── Step 5 → Store to DB
  │     • Save component_image + section_image to S3 (key: job_id)
  │     • Save model_zip to S3 (key: job_id) — IMMUTABLE
  │     • Write metadata row (tags, description, prompt, status: DONE)
  │     • Write per-step cost_log rows
  │     • Update job.total_cost_usd + job.total_tokens
  │
  └── Return: { job_id, files: { filename: content }, total_cost_usd }
```

### POST /jobs/{job_id}/save-to-model — Feedback Loop

```
POST /jobs/{job_id}/save-to-model
  │
  ├── Receive: { edited_files: { filename: content } }
  │
  ├── Fetch original model_zip from S3
  ├── Compute diff: edited_files vs model_zip contents
  ├── Extract improvement notes from diff
  │
  ├── Embed diff text → text-embedding-3-small
  │   ↳ Cost Log: { step: "diff_embed", model: "text-embedding-3-small",
  │                 input_tokens, cost_usd }
  │
  ├── Store to Vector DB:
  │   { job_id, embedding, tags, improvement_notes, diff_text }
  │
  ├── Save edited_files as user_zip in S3
  │
  └── Return: { status: "saved", improvement_summary }
```

### WebSocket — Live Generation Progress

```
WS /ws/jobs/{job_id}/progress

Server pushes updates as each pipeline step completes:

{ "step": "image_desc",   "status": "done",       "cost_so_far": 0.012 }
{ "step": "vector_fetch", "status": "done",        "cost_so_far": 0.013 }
{ "step": "code_gen",     "status": "in_progress", "cost_so_far": 0.013 }
{ "step": "code_gen",     "status": "done",         "cost_so_far": 0.029 }
{ "step": "packaging",   "status": "done",          "cost_so_far": 0.029 }
{ "step": "complete",    "files": { ... },           "total_cost": 0.029 }
```

The frontend uses this WebSocket to:
- Show the progress bar in the agent chat
- Update the live cost ticker in real time
- Populate the code editor and preview pane on `complete`

---

## 7. AI Pipeline (Orchestrated via LangChain)

The entire AI pipeline is built using the LangChain framework. This abstraction enables the application to dynamically swap API providers and model types at runtime based on configuration settings.

### Dynamic Model Factory

We utilize `LLMFactory` to instantiate LLMs and Embedding models. Swapping models is done by editing `.env` or changing the settings configuration:
- `IMAGE_DESC_PROVIDER` & `IMAGE_DESC_MODEL`: Handles visual analyzer queries (defaults: `google` / `gemini-1.5-flash` or `openai` / `gpt-4o`).
- `CODE_GEN_PROVIDER` & `CODE_GEN_MODEL`: Handles code generation queries (defaults: `anthropic` / `claude-sonnet-4-20250514` or `google` / `gemini-1.5-pro`).
- `EMBEDDING_PROVIDER` & `EMBEDDING_MODEL`: Handles RAG diff embeddings (defaults: `openai` / `text-embedding-3-small` or `google` / `text-embedding-004`).

### Model 1 — Image Description (Vision Model)

| | |
|-|-|
| **API** | LangChain Chat Model (GPT-4o Vision or Google Gemini 1.5 Flash) |
| **Input** | Component screenshot + optional full-section screenshot |
| **Output** | Structured Markdown: layout breakdown, div hierarchy, colors, typography, spacing, responsive hints |
| **Typical cost** | $0.01–0.08 per job (Gemini 1.5 Flash is highly cost-effective) |
| **Use** | Vision understanding for UI-to-structure conversion |

### Model 2 — Code Generation (LLM)

| | |
|-|-|
| **API** | LangChain Chat Model (Claude 3.5 Sonnet, Gemini 1.5 Pro, or GPT-4o) |
| **Input** | Image description + section image description + user prompt + system prompt + vector context |
| **Output** | `.liquid`, `.css`, `.js` (optional), `schema.json` (optional) |
| **Typical cost** | $0.05–0.18 per job (varies by provider token rates) |
| **Use** | Modular Shopify theme code generation based on strict rules |

### Model 3 — Embeddings & Vector RAG

| | |
|-|-|
| **API** | LangChain Embedding Client & PineconeVectorStore |
| **Input** | Diff text (user edits vs model output) |
| **Output** | 1536-dimension vector stored/retrieved from Pinecone index |
| **Typical cost** | < $0.001 per job |
| **Use** | Similarity search for retrieving relevant past corrections |

### System Prompt (`shopify-liquid-master-prompt-v1_4.md`)

This Markdown file is the engineering rulebook injected as the system prompt for every Claude call. It enforces:

- No `<h1>` tags inside sections (reserved for theme-level use)
- No `letter-spacing` properties
- No fixed `height` — use `min-height` for responsive behavior
- All spacing in multiples of 8px
- No `color_scheme` in schema settings
- Schema settings grouped by component (not alphabetical)
- JS files created only when genuinely interactive behavior is needed
- All images use `{{ image | image_url | image_tag }}`
- Accessibility: proper `aria-label`, `alt` text, semantic HTML
- SEO: structured headings, descriptive link text

> The system prompt file is versioned (`v1_4`). Increment the version when you modify rules. The filename stored in prompts/ should be updated and the `SYSTEM_PROMPT_VERSION` env variable bumped.

---

## 8. Database Design

### 8.1 File Storage (S3 / Cloudflare R2)

| Key Pattern | Content |
|-------------|---------|
| `jobs/{job_id}/component_image.{ext}` | Original component screenshot |
| `jobs/{job_id}/section_image.{ext}` | Full-section screenshot (if provided) |
| `jobs/{job_id}/model_zip.zip` | AI-generated ZIP — **immutable** |
| `jobs/{job_id}/user_zip.zip` | User-edited ZIP — overwritten on re-save |

### 8.2 Metadata DB (PostgreSQL)

**Table: `jobs`**

| Column | Type | Description |
|--------|------|-------------|
| `job_id` | UUID (PK) | Unique job identifier |
| `tags` | TEXT[] | Auto-generated tags (e.g. `["hero", "dark-theme"]`) |
| `description` | TEXT | Auto-generated job description |
| `user_prompt` | TEXT | User's customization instructions |
| `image_description` | TEXT | GPT-4o Vision output markdown |
| `section_image_provided` | BOOLEAN | Whether full-section image was uploaded |
| `status` | ENUM | `pending`, `processing`, `done`, `failed` |
| `total_cost_usd` | NUMERIC(12,6) | Sum of all step costs |
| `total_tokens` | INTEGER | Sum of all tokens used |
| `system_prompt_version` | VARCHAR | e.g. `v1_4` |
| `created_at` | TIMESTAMP | Job creation time |
| `updated_at` | TIMESTAMP | Last modified time |

### 8.3 Vector Database (Pinecone / pgvector)

**Collection: `liquid_improvements`**

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Unique record ID |
| `job_id` | UUID | Source job reference |
| `embedding` | VECTOR(1536) | text-embedding-3-small output |
| `tags` | TEXT[] | Tags for similarity filtering |
| `improvement_notes` | TEXT | Human-readable summary of what changed |
| `diff_text` | TEXT | Full diff (model output vs user edit) |
| `created_at` | TIMESTAMP | When this record was saved |

**Query pattern on generation:**
```python
# Retrieve top-3 most relevant past improvements for current job
results = vector_db.query(
    vector=embed(current_image_description + user_prompt),
    filter={"tags": {"$in": current_tags}},
    top_k=3
)
```

### 8.4 Cost Log DB (PostgreSQL)

**Table: `cost_logs`**

| Column | Type | Description |
|--------|------|-------------|
| `log_id` | UUID (PK) | Unique log entry |
| `job_id` | UUID (FK → jobs) | Parent job |
| `step` | ENUM | `image_desc`, `vector_fetch`, `code_gen`, `diff_embed` |
| `model` | VARCHAR | e.g. `gpt-4o`, `claude-sonnet-4-20250514` |
| `input_tokens` | INTEGER | Input token count |
| `output_tokens` | INTEGER | Output token count (0 for embeddings) |
| `cost_usd` | NUMERIC(12,6) | Calculated USD cost |
| `recorded_at` | TIMESTAMP | Step completion time |

---

## 9. Cost & Credit Tracking

Every API call in the pipeline is cost-tracked. The system records input tokens, output tokens, and USD cost per step, per job.

### Cost Calculation

```python
# services/cost_calculator.py — single source of truth for all pricing

PRICING = {
    "gpt-4o": {
        "input":  0.0025 / 1000,    # USD per token (update as providers change rates)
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

> ⚠️ Update `PRICING` whenever API providers change their rates. Never hardcode rates anywhere else in the codebase.

### What Is Tracked

| Step | Model | Tokens Tracked |
|------|-------|---------------|
| Image description | GPT-4o | Input (image + prompt) + Output |
| Section image description | GPT-4o | Input + Output (if section image provided) |
| Vector context fetch | text-embedding-3-small | Input only |
| Code generation | claude-sonnet-4-20250514 | Input + Output (output is most expensive) |
| Diff embedding (on save) | text-embedding-3-small | Input only |

### Live Cost Ticker

While a job is processing, the agent chat displays a real-time cost counter updated via the WebSocket connection. Each completed step appends its cost to the running total. In-progress steps show `estimating...` based on average token usage from historical jobs.

### Cost Dashboard (Right Panel Footer)

Visible in the right panel during and after generation:

- **Job total:** `$0.24` (7,412 tokens)
- **Step breakdown** (expandable): per-step model, tokens, cost
- **All-time total** (accessible via Settings): total USD spent, total tokens, avg cost per job, per-provider breakdown

### Cost API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/cost/summary` | All-time totals by API provider and token type |
| `GET` | `/cost/jobs` | Per-job cost list |
| `GET` | `/jobs/{job_id}/cost` | Step-by-step cost breakdown for one job |

### Example Response — `/jobs/{job_id}/cost`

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
      "cost_usd": 0.0000084
    },
    {
      "step": "code_gen",
      "model": "claude-sonnet-4-20250514",
      "input_tokens": 3201,
      "output_tokens": 438,
      "cost_usd": 0.01622
    }
  ]
}
```

---

## 10. Storage Rules

| Scenario | Model ZIP | User ZIP | Vector DB |
|----------|-----------|----------|-----------|
| Job generated | Saved ✅ | Not present | Not affected |
| User saves in editor (first time) | Unchanged ✅ | Saved ✅ | Diff embedded ✅ |
| User saves in editor (again) | Unchanged ✅ | Overwritten with new version | New diff embedded ✅ |
| User downloads + re-uploads externally | Unchanged ✅ | Overwritten ✅ | Diff embedded ✅ |
| New job generated | New ZIP saved ✅ | Not affected | Not affected |

> ⚠️ The model output ZIP (`model_zip`) is **immutable** after creation. It is the ground-truth record of what the AI produced and is never modified by any user action.

---

## 11. API Endpoints

### Generation & Jobs

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/generate` | Upload images + prompt → pipeline starts, returns job_id |
| `GET` | `/jobs` | List all jobs with status and cost |
| `GET` | `/jobs/{job_id}` | Get full job details, file list, status |
| `GET` | `/jobs/{job_id}/files` | Get all generated file contents (for editor population) |
| `GET` | `/jobs/{job_id}/download/model` | Download model-generated ZIP |
| `GET` | `/jobs/{job_id}/download/user` | Download user-edited ZIP |
| `DELETE` | `/jobs/{job_id}` | Delete job and all associated files |

### Feedback & Training

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/jobs/{job_id}/save-to-model` | Save edited files → diff embedded to Vector DB |
| `POST` | `/jobs/{job_id}/upload` | Upload external ZIP as user version |

### Cost

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/cost/summary` | All-time totals by provider and token type |
| `GET` | `/cost/jobs` | Per-job cost list |
| `GET` | `/jobs/{job_id}/cost` | Step-by-step cost breakdown |

### WebSocket

| Type | Endpoint | Description |
|------|----------|-------------|
| `WS` | `/ws/jobs/{job_id}/progress` | Real-time generation progress and cost stream |

---

## 12. Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React + TypeScript | IDE layout, chat, editor, preview |
| **Code Editor** | Monaco Editor | VS Code–engine code editing |
| **Liquid Renderer** | LiquidJS (client-side) | Live preview rendering |
| **Backend** | Python — FastAPI | API server, pipeline orchestration |
| **Real-time** | WebSockets (FastAPI native) | Live progress + cost streaming |
| **Image Analysis** | OpenAI GPT-4o Vision | Screenshot → structured description |
| **Code Generation** | Anthropic Claude API | Liquid/CSS/JS/schema generation |
| **Embeddings** | OpenAI text-embedding-3-small | Diff embedding for vector storage |
| **Vector Database** | Pinecone / pgvector | Similarity search over past corrections |
| **File Storage** | AWS S3 / Cloudflare R2 | Image and ZIP blob storage |
| **Metadata Database** | PostgreSQL | Job records, cost logs |
| **Migrations** | Alembic | DB schema versioning |
| **ZIP Handling** | Python `zipfile` | ZIP creation and extraction |

---

## 13. Environment Variables

```env
# ── AI APIs ──────────────────────────────────────────────────────────────────
OPENAI_API_KEY=sk-...                    # GPT-4o Vision + Embeddings
ANTHROPIC_API_KEY=sk-ant-...             # Claude code generation

# ── Vector Database ───────────────────────────────────────────────────────────
PINECONE_API_KEY=...
PINECONE_ENV=us-east-1
PINECONE_INDEX_NAME=liquid-improvements

# ── File Storage ──────────────────────────────────────────────────────────────
S3_BUCKET_NAME=shopify-liquid-generator
S3_REGION=ap-south-1
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...

# ── Database ──────────────────────────────────────────────────────────────────
DATABASE_URL=postgresql://user:password@localhost:5432/liquid_gen

# ── Application ───────────────────────────────────────────────────────────────
SECRET_KEY=your-secret-key
MAX_FILE_SIZE_MB=10
SYSTEM_PROMPT_VERSION=v1_4             # Must match filename in prompts/
CORS_ORIGINS=http://localhost:3000

# ── Cost Tracking ─────────────────────────────────────────────────────────────
ENABLE_COST_TRACKING=true              # Set false to skip cost logging in local dev
MAX_COST_PER_JOB_USD=2.00             # Optional: abort job if estimated cost exceeds this
COST_ALERT_THRESHOLD_USD=10.00        # Optional: notify when all-time spend crosses this

# ── Frontend ──────────────────────────────────────────────────────────────────
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_WS_BASE_URL=ws://localhost:8000
```

---

## 14. Getting Started

```bash
# ── 1. Clone ──────────────────────────────────────────────────────────────────
git clone https://github.com/your-username/shopify-liquid-generator.git
cd shopify-liquid-generator

# ── 2. Backend setup ──────────────────────────────────────────────────────────
cd backend
pip install -r requirements.txt
cp ../.env.example ../.env
# → Fill in API keys in .env

# ── 3. Database ───────────────────────────────────────────────────────────────
alembic upgrade head

# ── 4. Start backend ──────────────────────────────────────────────────────────
uvicorn main:app --reload --port 8000

# ── 5. Frontend setup ─────────────────────────────────────────────────────────
cd ../frontend
npm install

# ── 6. Start frontend ─────────────────────────────────────────────────────────
npm run dev
# → Opens at http://localhost:3000
```

### First Run Checklist

- [ ] `OPENAI_API_KEY` set and has GPT-4o access
- [ ] `ANTHROPIC_API_KEY` set and has Claude Sonnet access
- [ ] `PINECONE_API_KEY` set and index created
- [ ] `DATABASE_URL` pointing to a running Postgres instance
- [ ] `S3_BUCKET_NAME` bucket exists and credentials have read/write access
- [ ] `alembic upgrade head` run successfully (creates `jobs`, `cost_logs` tables)

---

## 15. Project Folder Structure

```
shopify-liquid-generator/
│
├── backend/
│   ├── main.py                              # FastAPI app + WebSocket setup
│   ├── routes/
│   │   ├── generate.py                      # POST /generate
│   │   ├── jobs.py                          # GET /jobs, GET /jobs/{id}
│   │   ├── upload.py                        # POST /jobs/{id}/upload
│   │   ├── save_to_model.py                 # POST /jobs/{id}/save-to-model
│   │   ├── cost.py                          # GET /cost/*, GET /jobs/{id}/cost
│   │   └── ws.py                            # WS /ws/jobs/{id}/progress
│   ├── services/
│   │   ├── image_description.py             # GPT-4o Vision call
│   │   ├── code_generation.py               # Claude API call
│   │   ├── zip_handler.py                   # ZIP create / extract
│   │   ├── vector_service.py                # Embed + query Vector DB
│   │   ├── diff_service.py                  # Compute file diffs for save-to-model
│   │   ├── preview_context.py               # Generate mock Shopify context from schema.json
│   │   └── cost_calculator.py               # PRICING dict + calculate_cost()
│   ├── models/
│   │   ├── job.py                           # SQLAlchemy model: jobs table
│   │   ├── cost_log.py                      # SQLAlchemy model: cost_logs table
│   │   └── schemas.py                       # Pydantic request/response schemas
│   ├── prompts/
│   │   └── shopify-liquid-master-prompt-v1_4.md   # Engineering rulebook for Claude
│   ├── db.py                                # DB connection + session setup
│   └── config.py                            # Environment variable loading
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   └── page.tsx                     # Root page — IDE layout
│   │   ├── components/
│   │   │   ├── AgentChat/
│   │   │   │   ├── AgentChat.tsx            # Left panel chat interface
│   │   │   │   ├── MessageBubble.tsx        # Individual chat message
│   │   │   │   ├── ImageUploadZone.tsx      # Drag-drop upload in chat
│   │   │   │   ├── ProgressBar.tsx          # Generation progress indicator
│   │   │   │   └── JobHistory.tsx           # Sidebar job list with cost badges
│   │   │   ├── CodeEditor/
│   │   │   │   ├── CodeEditor.tsx           # Monaco Editor wrapper
│   │   │   │   ├── FileExplorer.tsx         # File tree for generated files
│   │   │   │   └── FileTab.tsx              # Tab per open file
│   │   │   ├── Preview/
│   │   │   │   ├── PreviewPane.tsx          # Right panel iframe + controls
│   │   │   │   ├── ViewportSwitcher.tsx     # Mobile/Tablet/Desktop toggles
│   │   │   │   └── MockContextBuilder.ts   # schema.json → mock Shopify data
│   │   │   └── CostTracker/
│   │   │       ├── CostBadge.tsx            # Inline USD cost display
│   │   │       ├── CostDashboard.tsx        # Expandable all-time cost panel
│   │   │       └── LiveCostTicker.tsx       # Real-time cost during generation
│   │   ├── hooks/
│   │   │   ├── useWebSocket.ts              # WebSocket connection for progress
│   │   │   ├── useJobFiles.ts               # Fetch + manage generated file contents
│   │   │   └── useAgentState.ts             # Agent conversation state machine
│   │   ├── lib/
│   │   │   ├── api.ts                       # REST API client
│   │   │   └── liquidRenderer.ts            # LiquidJS wrapper for preview
│   │   └── types/
│   │       └── index.ts                     # Shared TypeScript types
│   ├── package.json
│   └── tsconfig.json
│
├── alembic/
│   └── versions/
│       ├── 001_create_jobs_table.py
│       └── 002_add_cost_log_table.py
│
├── .env.example
├── requirements.txt
├── README.md                                # This file
└── ARCHITECTURE.md                          # Detailed architecture diagrams
```

---

## 16. Engineering Standards & Rules

### Shopify Liquid Rules (from `shopify-liquid-master-prompt-v1_4.md`)

| Rule | Detail |
|------|--------|
| No `<h1>` in sections | Reserved for theme-level, not section-level |
| No `letter-spacing` | Avoid typographic overrides that break brand consistency |
| No fixed `height` | Always use `min-height` for responsive layouts |
| Spacing multiples of 8px | All padding/margin values must be 8, 16, 24, 32, 40, 48… |
| No `color_scheme` in schema | Not a valid Shopify schema setting type |
| Schema grouped by component | Not alphabetical — group related settings together |
| JS only when required | Do not create `.js` files for sections with no interactive behavior |
| Images via Liquid filter | Always `{{ image | image_url: width: 800 | image_tag }}` |
| Accessible markup | `aria-label`, `alt`, semantic HTML5 elements throughout |

### Code Quality Expectations

- All Python services are async (`async def`)
- All API errors return structured JSON: `{ "error": "...", "detail": "..." }`
- Cost is logged **immediately** after each API call — not batched
- No business logic in route files — routes call services only
- `PRICING` dict in `cost_calculator.py` is the **only** place rates are defined
- Frontend components are single-responsibility — no component handles both UI and API calls
- All file diffs computed server-side — never trust client-reported diffs

### Versioning

| Artifact | Versioning Strategy |
|----------|-------------------|
| System prompt | Filename includes version: `shopify-liquid-master-prompt-v1_4.md` |
| DB schema | Alembic migration files with sequential numbering |
| API | URL versioning when breaking changes are needed (`/v2/generate`) |
| Vector embeddings | Tag records with `system_prompt_version` for future re-indexing |

---

## 📝 Notes

- Each generation job is fully isolated by `job_id` — no data bleeds between jobs
- The Vector DB improves continuously — every "Save to Model" action makes future generations better for similar section types
- Cost tracking adds negligible overhead — a single DB insert after an API call that already took 1–15 seconds
- The `model_zip` is immutable by design — it is the audit record of exactly what the AI produced, independent of user edits
- Preview rendering uses LiquidJS with mock data, not a real Shopify environment — complex Liquid features (cart, metafields) will not render; this is intentional and expected
- The agent's two-image flow (component + full section) is optional but strongly recommended for layout-sensitive sections (hero, full-width banners, multi-column grids)

---

*Last updated: May 2026 | Version 2.0 — IDE layout, agent flow, live preview, in-editor editing, Save to Model*
