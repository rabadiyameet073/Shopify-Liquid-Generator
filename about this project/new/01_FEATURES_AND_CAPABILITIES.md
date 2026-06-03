# 🛍️ Shopify Liquid Generator v2.0 — Complete Features & Capabilities Guide

> **Who is this for?** This document is written for beginners and anyone joining the project who wants to understand *what* the system does, *why* each feature exists, and *how* all the pieces connect. No prior experience with the project is needed.

---

## 📌 What Is This Project?

**Shopify Liquid Generator** is an AI-powered web application that works like a smart code editor. You upload a screenshot of a Shopify store section (like a hero banner or product card), chat with an AI agent about what you want, and the system automatically writes all the code for you — the Shopify Liquid template, CSS styles, JavaScript behavior, and the schema configuration.

Think of it as **"describe a UI, get production-ready Shopify code in seconds."**

The finished code can be previewed live, edited inside the app, and every improvement you make is fed back into the AI so future code gets even better automatically.

---

## 🗺️ Feature Overview Map

```
Shopify Liquid Generator v2.0
│
├── 🖥️  Feature 1  — VS Code-Style IDE Layout (3-panel interface)
├── 🤖  Feature 2  — AI Agent Conversation Flow (guided chat)
├── 🧠  Feature 3  — Multi-Step AI Generation Pipeline
├── ✏️  Feature 4  — Monaco Code Editor (in-browser VS Code)
├── 👁️  Feature 5  — Live Preview System (see the code rendered instantly)
├── 💾  Feature 6  — Save to Model / Feedback Loop (the AI learns from edits)
├── 💰  Feature 7  — Real-Time Cost & Credit Tracking
├── 📂  Feature 8  — Job History & Management
├── 🔌  Feature 9  — WebSocket Real-Time Progress Updates
├── ☁️  Feature 10 — File Storage System (S3 / Cloudflare R2)
├── 🔍  Feature 11 — Vector Database & RAG (AI learns from past corrections)
├── 🗄️  Feature 12 — PostgreSQL Metadata & Cost Databases
├── 📦  Feature 13 — External ZIP Upload (edit code outside and re-import)
├── 📏  Feature 14 — Shopify Liquid Engineering Standards (built-in rules)
└── 🌐  Feature 15 — Full REST & WebSocket API
```

---

## 🖥️ Feature 1 — VS Code-Style IDE Layout

### What It Is
The entire application is a single web page that looks and behaves like a code editor (similar to VS Code). It is split into three resizable panels side by side so you can see the chat, the code, and the preview all at the same time.

### Why It Exists
Instead of jumping between a chat window, a code file, and a browser preview in separate tabs, everything lives in one place. This dramatically speeds up the workflow of "generate → review → edit → preview."

### Sub-Features

---

#### 1.1 Left Panel — Agent Chat
**What it is:** A conversational chat interface (like WhatsApp or Slack) where you talk to the AI agent.

**Description:** This is where everything starts. The AI agent walks you through the process step by step — asking you to upload images, asking what you want, and then showing you the progress while it generates code. After generation, you can type follow-up instructions here to regenerate or adjust the output.

**Sub-components inside Left Panel:**

| Sub-Component | What It Does |
|---|---|
| **Job History Sidebar** | A collapsible list on the left edge showing all your previous jobs. Each job shows a label, its status, and how much it cost (e.g. "$0.24"). Click any past job to reload it. |
| **Conversation Thread** | The main chat area showing the back-and-forth between the AI agent (shown in one color) and you (shown in another color), rendered as speech bubbles. |
| **Component Image Upload Zone** | A drag-and-drop upload box that appears inside the chat when the agent asks for your UI screenshot. Accepts PNG, JPG, WEBP. |
| **Section Image Upload Zone** | A second upload zone that appears when the agent asks for a full-page/section screenshot to understand layout context. This is optional but recommended. |
| **Agent State Indicator** | A small label that shows what state the AI is currently in (e.g. "Waiting for image", "Generating", "Review Mode"). Helps you know what the agent expects next. |
| **Generation Progress Bar** | A progress bar that appears during code generation (e.g. "▓▓▓▓░░ 60% — Writing Liquid template...") so you can see which step is running. |
| **Live Cost Ticker** | A real-time counter (e.g. "$0.012... $0.024...") that shows how much the current generation is costing you as each AI step completes. |
| **Text Input Bar** | A free-text input at the bottom of the chat where you type your customization instructions or follow-up messages to the agent. |

---

#### 1.2 Center Panel — File Explorer + Code Editor
**What it is:** A file browser and code editor — like opening a project folder in VS Code.

**Description:** Once code is generated, all the files appear here. You can click any file to open it in the editor and make changes directly. Every file you edit is tracked, and changes appear live in the preview panel on the right.

**Sub-components inside Center Panel:**

| Sub-Component | What It Does |
|---|---|
| **File Explorer (Tree View)** | A collapsible directory showing all generated files organized by folder: `sections/`, `assets/`, `schema/`, `meta/`. Click a file to open it. |
| **File Tabs** | Like browser tabs, each open file gets its own tab at the top of the editor. You can have multiple files open at once and switch between them. |
| **Unsaved Indicator** | A small dot (●) appears on a tab when that file has local changes that haven't been saved to the server yet. Works like VS Code's unsaved file indicator. |
| **Monaco Code Editor** | The actual code editing area. This is the same engine that powers VS Code. You can type, paste, and edit code here with full syntax highlighting. |
| **Auto-Language Detection** | The editor automatically detects the file type (`.liquid`, `.css`, `.js`, `.json`) and applies the correct syntax highlighting rules. |

---

#### 1.3 Right Panel — Live Preview
**What it is:** A browser-inside-the-browser that shows you exactly what your generated code looks like rendered.

**Description:** Every time you save changes in the code editor, the preview automatically refreshes to show the updated output. You can also switch between mobile, tablet, and desktop viewport sizes to test responsiveness.

**Sub-components inside Right Panel:**

| Sub-Component | What It Does |
|---|---|
| **Preview iFrame** | A sandboxed area that renders the Liquid template with CSS and JS applied, using placeholder/mock data so you see what a real Shopify section would look like. |
| **Viewport Switcher** | Three buttons: Mobile (375px wide), Tablet (768px), Desktop (1280px). Clicking each one resizes the preview to simulate different screen sizes. |
| **Save to Model Button** | A prominent button that, when clicked, sends your edited files to the backend to be learned from. This is the "teach the AI" button. |
| **Cost Summary** | Displays the total token count and USD cost for the current job (e.g. "7,412 tokens — $0.24"). |
| **Mock Context Label** | Shows the current preview context (what mock Shopify data is being injected) so you understand what the placeholder values represent. |

---

## 🤖 Feature 2 — AI Agent Conversation Flow

### What It Is
The AI agent is not just a chatbot — it is a **structured state machine** that guides you through a specific multi-step workflow. It knows exactly what to ask for at each step and won't move forward until it has what it needs.

### Why It Exists
A simple chat interface would leave you guessing what to type. The agent eliminates guesswork by proactively asking you for what it needs at each step, in the right order.

### Sub-Features

---

#### 2.1 Agent State Machine
**What it is:** The agent has defined "states" — like stages in a process — and moves through them in order.

**The States:**

| State | What Is Happening | What You Need to Do |
|---|---|---|
| `IDLE` | The agent is waiting for you to start a new job. | Click "New Job" or type something. |
| `WAITING_FOR_COMPONENT_IMAGE` | The agent is asking for a screenshot of the UI component you want to build (e.g. a product card). | Upload a PNG/JPG/WEBP screenshot. |
| `WAITING_FOR_SECTION_IMAGE` | The agent is asking for a full-page screenshot to understand the layout context (how many columns, spacing, etc.). | Upload a second screenshot, or click "Skip". |
| `WAITING_FOR_PROMPT` | The agent is asking what customizations you want (e.g. "dark theme, CTA button, mobile-first"). | Type your instructions in the chat. |
| `GENERATING` | The AI pipeline is running. GPT-4o is analyzing images, Claude is writing code. | Wait. Watch the progress bar. |
| `REVIEW_MODE` | Generation is done! Files are loaded into the editor. Preview is showing. | Edit code, view preview, save, or ask for changes. |
| `REGENERATING` | You asked for a change and the pipeline is running again with your updated instructions. | Wait again. |

---

#### 2.2 Two-Image Upload Flow
**What it is:** The agent requests two separate images instead of one — a close-up component image and a full-section context image.

**Why it matters:** With just a close-up of a product card, the AI doesn't know if it's in a 2-column, 3-column, or full-width layout. The full-section screenshot gives the AI the container context so it generates accurate CSS grid/flexbox rules.

```
Component Image Only:         Full Section Image Added:
┌────────────────┐            ┌──────────────────────────────────┐
│  [Product Card]│            │ [Card]  [Card]  [Card]  [Card]   │
└────────────────┘            │       max-width: 1280px          │
  → Width unknown             └──────────────────────────────────┘
  → No column info              → Generates a 4-column CSS grid
```

**Sub-steps:**
- Step 0: Agent greets you and explains the process
- Step 1: Agent requests the component/element screenshot
- Step 2: Agent requests the full-section/page screenshot (optional but recommended)
- Step 3: Agent asks for your text customization instructions
- Step 4: Agent confirms it understood and starts generation
- Step 5: Agent shows progress with cost updates in real time
- Step 6: Agent shows completion message with file summary

---

#### 2.3 Review & Edit Loop
**What it is:** After generation, the agent stays active in `REVIEW_MODE` and supports follow-up instructions.

**Description:** You can type new instructions after seeing the result (e.g. "make the background dark blue" or "add a testimonials row"). The agent will re-run the generation pipeline with the updated context and replace the files. This loop can repeat as many times as you want.

---

## 🧠 Feature 3 — Multi-Step AI Generation Pipeline

### What It Is
When you hit "Generate", the backend runs a 5-step automated pipeline involving three different AI models in sequence.

### Why It Exists
No single AI model does everything perfectly. GPT-4o is best at reading images. Claude is best at writing structured, rule-following code. OpenAI's embedding model is best at finding similar patterns in a database. The pipeline chains them together so each does what it does best.

### Sub-Features

---

#### 3.1 Step 0 — Job Setup
**What it does:** The backend receives your images and prompt, creates a unique Job ID (a UUID like `a3f2e1c9-...`), and sets the job status to `PROCESSING`. This Job ID is used to track everything — every file, every cost log, every database record — so nothing gets mixed up between different users or jobs.

---

#### 3.2 Step 1 — Image Description (LangChain Vision Model)
**What it does:** The backend sends your screenshot(s) to the configured vision model (such as Google Gemini 1.5 Flash/Pro or OpenAI GPT-4o Vision) using LangChain. The model analyzes the image and writes a detailed **Markdown description** of what it sees.

**Output example:**
```
- Layout: 3-column grid, max-width 1280px, 24px gap
- Element: Product card with image, title, price, and CTA button
- Colors: White background, dark gray text (#1a1a1a), orange CTA (#e85d04)
- Typography: 18px heading, 14px price, 12px label
- Responsive hints: Cards stack to 1-column below 768px
```

**Cost:** ~$0.01–$0.08 per job depending on model and image size (Gemini is highly cost-efficient).
**Why LangChain Vision:** It allows switching seamlessly between OpenAI and Google Gemini vision models without altering the code.

---

#### 3.3 Step 2 — Vector Context Fetch (RAG)
**What it does:** Before writing any code, the system searches the **Vector Database** for past human corrections that are similar to the current job. It generates a list of "known improvements" to inject into the LLM's prompt.

**How it works:**
1. The image description text is converted to a mathematical vector (such as a list of 1,536 numbers representing its meaning) using the configured LangChain embedding client.
2. The LangChain PineconeVectorStore is queried for the most similar past corrections.
3. The top 3 most relevant corrections are returned as plain English notes.

**Output injected into Prompt:**
```
Based on past human corrections for similar sections:
- Correction 1: Use CSS custom properties for colors, not hardcoded hex values
- Correction 2: Use min-height instead of fixed height for responsive sections
- Correction 3: Group schema settings by component, not alphabetically
```

**Cost:** < $0.001 per job (embeddings are very cheap).

---

#### 3.4 Step 3 — Code Generation (LangChain Generation Model)
**What it does:** The configured code generation LLM (such as Anthropic Claude, Google Gemini 1.5 Pro, or OpenAI GPT-4o) receives the complete context bundle via LangChain ChatPromptTemplate and writes all the code files.

**Context bundle sent to LLM:**
- The image description (from Step 1)
- The full-section image description (if provided)
- Your text prompt / customization instructions
- The system prompt (engineering rules — see Feature 14)
- The vector context (past corrections — from Step 2)

**Output files generated:**

| File | What It Is |
|---|---|
| `sections/section-name.liquid` | The main Shopify Liquid template file — the HTML structure with Liquid tags |
| `assets/section-name.css` | All the CSS styles for the section |
| `assets/section-name.js` | JavaScript for interactive behavior (only created if genuinely needed) |
| `schema/section-name.json` | The Shopify schema — defines what settings appear in the theme editor |
| `meta/tags.json` | Auto-generated tags for the job (e.g. `["hero", "dark-theme", "cta"]`) |
| `meta/description.md` | A human-readable description of the generated section |

**Cost:** ~$0.05–$0.18 per job.
**Why LangChain LLMs:** Leverages the best LLMs for code generation with simple provider configuration.

---

#### 3.5 Step 4 — ZIP Packaging
**What it does:** All generated files are packaged into a ZIP archive (`model_zip.zip`) with the correct Shopify folder structure. This ZIP is **immutable** — it is permanently sealed as the record of exactly what the AI produced. It is never overwritten, even when the user edits files.

**Why immutable:** The original model ZIP is your audit trail. You always know what the AI produced vs. what a human changed.

---

#### 3.6 Step 5 — Database Writes (Parallel)
**What it does:** Multiple records are written simultaneously:
- The images and ZIP are uploaded to file storage (S3/R2)
- A metadata row is written to PostgreSQL with job details, tags, description, prompt
- Individual cost log rows are written for each pipeline step
- The job total cost and token count are updated

**Pipeline completes and the frontend is notified via WebSocket.**

---

## ✏️ Feature 4 — Monaco Code Editor

### What It Is
The center panel uses **Monaco Editor** — the exact same engine that powers Microsoft VS Code — running inside the browser.

### Why It Exists
A basic `<textarea>` would be clunky for editing code. Monaco gives developers a professional editing experience directly inside the app without needing to install anything.

### Sub-Features

| Sub-Feature | Description |
|---|---|
| **Syntax Highlighting** | Code is color-coded based on its type: Liquid tags appear in one color, CSS properties in another, JSON keys in another. Makes code much easier to read. |
| **Auto-Completion** | As you type Shopify Liquid tags like `{%`, the editor suggests completions (like `{% schema %}`, `{% stylesheet %}`, etc.). Saves time and prevents typos. |
| **Inline Error Highlighting** | If your JSON schema file has a syntax error (like a missing comma), the editor underlines it in red immediately. You don't have to save and reload to find the error. |
| **Multi-Tab Support** | Each open file gets its own tab. You can have the `.liquid`, `.css`, and `.json` files all open at once and switch between them instantly. |
| **Unsaved Change Tracking** | A dot (●) appears on any tab that has unsaved local changes. The dot disappears when changes are saved to the server. |
| **Keyboard Shortcuts** | Ctrl+S (Windows) or Cmd+S (Mac) saves the current file and triggers a preview refresh automatically. Standard VS Code shortcuts like multi-cursor editing also work. |
| **Auto Language Detection** | The editor detects file type from the extension (`.liquid`, `.css`, `.js`, `.json`) and applies the correct grammar rules and highlighting automatically. |

---

## 👁️ Feature 5 — Live Preview System

### What It Is
The right panel shows a live, rendered preview of the generated Shopify section using real HTML/CSS rendering with mock Shopify data.

### Why It Exists
Shopify Liquid files cannot be previewed without a real Shopify environment normally. The Live Preview system solves this by using a client-side Liquid renderer (LiquidJS) and injecting mock data, so you see approximately what the section will look like before uploading it to a real Shopify store.

### Sub-Features

---

#### 5.1 Preview iFrame Rendering
**What it does:** The preview is a sandboxed `<iframe>` (a browser window within the browser). On every save, the system:
1. Takes the `.css` content and wraps it in a `<style>` block
2. Takes the `.js` content and wraps it in a `<script>` block
3. Renders the `.liquid` template through LiquidJS with mock data
4. Injects all three into the iframe

**Why sandboxed:** Running code in an iframe with `sandbox` attributes prevents any generated JS from accessing cookies, local storage, or parent page data. It is a security boundary.

---

#### 5.2 Mock Shopify Context Generator
**What it does:** Shopify Liquid templates reference variables like `{{ section.settings.heading }}`. Since you are not running a real Shopify store, the preview system reads your `schema.json` and automatically creates placeholder values for every setting.

**Mock value rules:**

| Schema Setting Type | Mock Value Used in Preview |
|---|---|
| `text` | "Sample heading text" |
| `richtext` | `<p>Sample paragraph content</p>` |
| `image_picker` | A 300×200 gray placeholder image |
| `color` | `#000000` (black) |
| `range` | The midpoint between min and max values |
| `checkbox` | `true` (checked by default) |
| `select` | The first available option value |
| `url` | `#` (a no-op link) |

**Why this matters:** You get a visual preview without needing a real Shopify account, product catalog, or theme.

---

#### 5.3 Viewport Switcher
**What it does:** Three toggle buttons resize the preview iframe to simulate different device sizes.

| Button | Width Simulated | Purpose |
|---|---|---|
| Mobile | 375px | Simulates an iPhone-sized screen |
| Tablet | 768px | Simulates an iPad-sized screen |
| Desktop | 1280px | Simulates a standard laptop/monitor screen |

**Why it exists:** Shopify sections must look good on all screen sizes. Testing all three without leaving the app saves time.

---

#### 5.4 Auto-Refresh on Save
**What it does:** Every time you press Ctrl+S / Cmd+S in the code editor, the preview automatically regenerates and refreshes. You don't need to click a refresh button. A manual refresh button is also available for cases where you want to force a reload.

---

## 💾 Feature 6 — Save to Model (Feedback Loop)

### What It Is
The "Save to Model" button is the core **continuous learning** mechanism. Every time you edit the generated code and click this button, your changes are permanently stored and used to improve all future code generation.

### Why It Exists
AI models don't improve from usage unless you explicitly retrain them. "Save to Model" is the lightweight alternative — it stores a **diff** (a record of exactly what changed) in the Vector Database. The next time the AI generates a similar type of section, it reads those stored improvements and applies them automatically.

**Result: The more people use and correct the system, the better it gets for everyone — with zero manual retraining.**

### Sub-Features

---

#### 6.1 Diff Computation (Server-Side)
**What it does:** When you click "Save to Model", the backend:
1. Fetches the original `model_zip` (the sealed AI output) from file storage
2. Compares it line-by-line to your edited files
3. Produces a diff showing exactly what you changed

**Why server-side:** Diffs are always computed on the server. The client is never trusted to report its own diff — this prevents errors and tampering.

**Example diff output:**
```diff
- height: 400px;
+ min-height: 400px;

- color: #e85d04;
+ color: var(--color-accent);

- padding: 15px;
+ padding: 16px;
```

---

#### 6.2 Diff Embedding into Vector Database
**What it does:** The diff text is converted into a mathematical vector using OpenAI's `text-embedding-3-small` model (a 1,536-dimensional vector). This vector is stored in the Vector Database alongside:
- The job ID (which job produced this correction)
- The tags (e.g. `["hero", "dark-theme"]`)
- A human-readable improvement summary
- The full diff text

**Why embed the diff:** Storing it as a vector allows the system to find *semantically similar* improvements for future jobs — not just exact tag matches.

---

#### 6.3 User ZIP Storage
**What it does:** Your edited files are also packaged as a new ZIP (`user_zip.zip`) and saved to file storage alongside the original `model_zip`. The `model_zip` is never touched.

**Storage behavior:**

| Action | `model_zip` | `user_zip` | Vector DB |
|---|---|---|---|
| Job generated | Created ✅ | Not present | No change |
| First "Save to Model" | Unchanged ✅ | Created ✅ | New record ✅ |
| Second "Save to Model" | Unchanged ✅ | Overwritten ✅ | New record ✅ |
| External upload | Unchanged ✅ | Overwritten ✅ | New record ✅ |

---

#### 6.4 Improvement Summary Response
**What it does:** After a successful save, the backend returns a human-readable improvement summary shown in the agent chat, such as:
- "Changed 3 CSS values from fixed to variable-based"
- "Switched `height` to `min-height` in 2 locations"
- "Added padding to schema settings instead of hardcoding"

---

## 💰 Feature 7 — Real-Time Cost & Credit Tracking

### What It Is
Every single AI API call in the entire system is cost-tracked. The system records how many tokens were used, which model was used, and how much it cost in USD — per step, per job, in real time.

### Why It Exists
AI APIs charge per token. Without tracking, you have no idea what you're spending. This system gives you full transparency — live during generation, and historical after the fact.

### Sub-Features

---

#### 7.1 Per-Step Cost Logging
**What it does:** Immediately after each AI call completes, a row is inserted into the `cost_logs` table in PostgreSQL with:
- Which step ran (e.g. `image_desc`, `code_gen`)
- Which model was used (e.g. `gpt-4o`, `claude-sonnet-4-20250514`)
- How many input tokens were used
- How many output tokens were used
- The exact cost in USD

**Why immediately:** Cost is logged right after the API call — not batched at the end. If the job fails midway, you still have accurate records of what was spent.

---

#### 7.2 Pricing Dictionary (Single Source of Truth)
**What it does:** All pricing rates are stored in one place — `cost_calculator.py` — and never hardcoded anywhere else.

```python
PRICING = {
    "gpt-4o":                    { "input": $0.0025/1k, "output": $0.010/1k  },
    "claude-sonnet-4-20250514":  { "input": $0.003/1k,  "output": $0.015/1k  },
    "text-embedding-3-small":    { "input": $0.00002/1k, "output": $0.0       },
}
```

**Why one place:** If a provider changes their rates, you update one file and every cost calculation across the entire codebase is updated automatically.

---

#### 7.3 Live Cost Ticker in Chat
**What it does:** While a job is generating, the agent chat shows a live counter that updates in real time as each pipeline step completes (powered by WebSocket).

Example of what you see:
```
Step 1 (GPT-4o Vision) ✅ — $0.012
Step 2 (Vector Fetch)  ✅ — $0.000
Step 3 (Claude Sonnet) ⏳ — estimating...
Running total: $0.012
```

---

#### 7.4 Cost Summary in Preview Panel
**What it does:** After generation, the right panel shows:
- **Job Total:** Total USD spent + total tokens used for this job
- **Step Breakdown (expandable):** Per-step model, token counts, and cost
- **All-time Total (via Settings):** Total USD ever spent, total tokens, average cost per job, breakdown by AI provider

---

#### 7.5 Cost API Endpoints
**What it does:** Exposes three API endpoints so you can query cost data programmatically or build dashboards.

| Endpoint | Returns |
|---|---|
| `GET /cost/summary` | All-time totals broken down by AI provider |
| `GET /cost/jobs` | A list of every job and its total cost |
| `GET /jobs/{job_id}/cost` | Step-by-step breakdown for one specific job |

---

#### 7.6 Cost Safety Limits
**What it does:** Two optional environment variables protect against runaway costs:
- `MAX_COST_PER_JOB_USD=2.00` — If a single job's estimated cost exceeds $2.00, the job is aborted before it finishes.
- `COST_ALERT_THRESHOLD_USD=10.00` — Triggers a notification when all-time spend crosses $10.00.

---

## 📂 Feature 8 — Job History & Management

### What It Is
Every generation run is called a "job." The system keeps a complete record of every job ever created, so you can revisit, re-download, or delete past work.

### Sub-Features

| Sub-Feature | Description |
|---|---|
| **Job History Sidebar** | A collapsible panel on the left edge of the chat that lists all past jobs. Each entry shows the job name/tags, creation date, status, and cost badge. |
| **Job Status Tracking** | Each job has a status: `pending` (just created), `processing` (pipeline running), `done` (complete), `failed` (something went wrong). |
| **Reload Past Job** | Clicking a past job in the sidebar reloads its files into the code editor and live preview, exactly as they were left. |
| **Download Model ZIP** | You can download the original AI-generated ZIP (`model_zip`) at any time. |
| **Download User ZIP** | You can download the user-edited ZIP (`user_zip`) if you have saved edits. |
| **Delete Job** | Permanently removes a job and all its associated files from storage and the database. |
| **Job Cost Badge** | Each job in the history sidebar shows a small badge with its total cost in USD (e.g. "$0.24") for quick reference. |

---

## 🔌 Feature 9 — WebSocket Real-Time Progress Updates

### What It Is
A persistent, two-way connection between the browser and the backend server that pushes live updates to the frontend as the generation pipeline runs — no page refreshing needed.

### Why It Exists
Without WebSockets, you would have to repeatedly ask the server "are you done yet?" (called polling). WebSockets let the server push updates the instant they happen, making the live progress bar and live cost ticker possible.

### How It Works

1. When a generation job starts, the frontend opens a WebSocket connection to `/ws/jobs/{job_id}/progress`
2. As each pipeline step completes on the backend, the server **pushes** a message to the frontend
3. The frontend uses these messages to update the progress bar and cost ticker

**Example messages pushed by the server:**
```json
{ "step": "image_desc",   "status": "done",        "cost_so_far": 0.012 }
{ "step": "vector_fetch", "status": "done",         "cost_so_far": 0.013 }
{ "step": "code_gen",     "status": "in_progress",  "cost_so_far": 0.013 }
{ "step": "code_gen",     "status": "done",          "cost_so_far": 0.029 }
{ "step": "complete",     "files": { ... },           "total_cost": 0.029 }
```

4. The `complete` message includes the full file contents, which are used to populate the code editor and trigger the first preview render.

---

## ☁️ Feature 10 — File Storage System

### What It Is
All images and ZIP files are stored in cloud object storage — either **AWS S3** or **Cloudflare R2** (they use the same API so either works as a drop-in replacement).

### Why Cloud Storage
Storing large binary files (images, ZIPs) in a database is bad practice — it makes the database slow and expensive. Cloud object storage is designed for exactly this: cheap, fast, and infinitely scalable binary file storage.

### Sub-Features

#### 10.1 File Key Structure
Every file is stored with a predictable path pattern so it can always be found from the `job_id`:

| File | Storage Path |
|---|---|
| Component screenshot | `jobs/{job_id}/component_image.png` |
| Full-section screenshot | `jobs/{job_id}/section_image.png` |
| AI-generated ZIP | `jobs/{job_id}/model_zip.zip` ← immutable |
| User-edited ZIP | `jobs/{job_id}/user_zip.zip` ← overwritten on re-save |

#### 10.2 Model ZIP Immutability
**What it does:** The `model_zip` is **write-once, read-many**. After it is created and uploaded, no process in the entire system is allowed to overwrite it.

**Why:** It is the permanent, unmodifiable audit record of exactly what the AI produced. If a user edits the code and saves, those edits go to `user_zip`, never `model_zip`. This lets you always compare "what the AI made" vs. "what the human improved."

---

## 🔍 Feature 11 — Vector Database & RAG (Retrieval-Augmented Generation)

### What It Is
A **Vector Database** stores past human corrections as mathematical vectors (lists of numbers that represent meaning). When a new job is run, the system searches for similar past corrections and injects them into the AI's prompt, making the AI smarter for each new job without any retraining.

This pattern is called **RAG (Retrieval-Augmented Generation)**.

### Why It Exists
Every time a user edits AI-generated code and saves it, they are implicitly saying "the AI got this wrong, here's the right way." The Vector Database captures these corrections so the AI can learn from them on the next job.

### Sub-Features

#### 11.1 Pinecone / pgvector Support
The system supports two Vector DB backends integrated via LangChain's VectorStore abstraction:
- **Pinecone:** A managed cloud Vector Database, utilized via LangChain's `PineconeVectorStore`.
- **pgvector:** A PostgreSQL extension that adds vector support, integrated using LangChain's pgvector client.

#### 11.2 Vector Record Structure
Each record stored in the Vector DB contains:

| Field | What It Contains |
|---|---|
| `id` | Unique record identifier |
| `job_id` | Which job this correction came from |
| `embedding` | Vector representing the semantic meaning of the diff (e.g., 1,536 dimensions for OpenAI or 768 for Gemini) |
| `tags` | The section type tags (e.g. `["hero", "product-card"]`) |
| `improvement_notes` | Plain English summary of the improvement |
| `diff_text` | The full text diff (what changed) |
| `created_at` | When this was saved |

#### 11.3 Similarity Search at Generation Time
**What it does:** When generating a new job, Step 2 of the pipeline:
1. Takes the image description + user prompt text.
2. Converts it to a vector using LangChain's dynamic embeddings client (OpenAI or Google GenAI).
3. Finds the top-3 most similar vectors in the database (optionally filtered by matching tags) using LangChain's similarity search.
4. Returns those 3 records' improvement notes and diffs as context.

**Query in code:**
```python
# similarity search via LangChain VectorStore
docs = vector_store.similarity_search(
    query=image_description + user_prompt,
    k=3,
    filter={"tags": {"$in": current_tags}}
)
```

**Result:** The LLM gets told about the most relevant past human corrections before it writes a single line of code.

---

## 🗄️ Feature 12 — PostgreSQL Metadata & Cost Databases

### What It Is
Two PostgreSQL tables store structured metadata about jobs and their costs. These are the "brain" of the system — everything except the actual files lives here.

### Sub-Features

#### 12.1 `jobs` Table — Job Metadata
Stores one row per generation job. Key columns:

| Column | What It Stores |
|---|---|
| `job_id` | UUID — the unique ID for this job (links everything together) |
| `tags` | Auto-generated tags (e.g. `["hero", "dark-theme", "cta-button"]`) |
| `description` | Human-readable job description |
| `user_prompt` | Exactly what you typed as your instructions |
| `image_description` | The full Markdown output from GPT-4o Vision |
| `section_image_provided` | Did you upload a full-section image? true/false |
| `status` | `pending`, `processing`, `done`, or `failed` |
| `total_cost_usd` | Total USD spent on this job |
| `total_tokens` | Total tokens used across all AI calls |
| `system_prompt_version` | Which version of the Shopify rules prompt was used (e.g. `v1_4`) |
| `created_at` / `updated_at` | Timestamps |

#### 12.2 `cost_logs` Table — Per-Step Cost Records
Stores one row per AI API call. Key columns:

| Column | What It Stores |
|---|---|
| `log_id` | Unique ID for this log entry |
| `job_id` | Links back to the parent job |
| `step` | Which pipeline step ran (`image_desc`, `vector_fetch`, `code_gen`, `diff_embed`) |
| `model` | Which AI model was called (e.g. `gpt-4o`) |
| `input_tokens` | How many input tokens were used |
| `output_tokens` | How many output tokens were generated |
| `cost_usd` | Exact USD cost for this step |
| `recorded_at` | Timestamp |

#### 12.3 Database Migrations with Alembic
**What it is:** Alembic is a database migration tool. Instead of manually running SQL commands to create or modify tables, you write migration files in Python and Alembic tracks which ones have been applied.

**Files:**
- `001_create_jobs_table.py` — Creates the `jobs` table
- `002_add_cost_log_table.py` — Creates the `cost_logs` table

Run `alembic upgrade head` to apply all pending migrations.

---

## 📦 Feature 13 — External ZIP Upload

### What It Is
Instead of only editing code inside the browser, you can download the generated ZIP, edit the files in your own code editor (VS Code, etc.), zip them back up, and re-upload to the server. The system treats this exactly like an in-IDE edit.

### Why It Exists
Some developers prefer editing in their local development environment. Some edits (like complex refactors) are easier in a desktop editor. This feature accommodates both workflows without breaking the feedback loop.

### How It Works
1. Download the `model_zip` from the app
2. Unzip, edit the files locally in VS Code or any editor
3. Re-zip the files (maintaining the same folder structure)
4. Upload via `POST /jobs/{job_id}/upload`
5. Backend receives the ZIP, stores it as `user_zip`, computes the diff vs `model_zip`, and embeds it in the Vector DB exactly like an in-IDE save

---

## 📏 Feature 14 — Shopify Liquid Engineering Standards

### What It Is
A built-in set of strict coding rules (stored in `shopify-liquid-master-prompt-v1_4.md`) that is injected into every Claude code generation call as the **system prompt**. These rules ensure every generated file follows Shopify best practices and avoids common mistakes.

### Why It Exists
Without strict rules, AI-generated Shopify code often includes mistakes like hardcoded colors (not theme-editor-friendly), fixed heights (not responsive), or `<h1>` tags in section files (reserved for the theme level). The engineering rules prevent these at the source.

### The Rules

| Rule | What It Prevents |
|---|---|
| No `<h1>` inside sections | `<h1>` is reserved for the theme-level page title, not individual sections. Using it in sections breaks SEO. |
| No `letter-spacing` property | Overrides brand typography in ways Shopify themes don't expect. |
| No fixed `height` values | Fixed heights break on different screen sizes. Always use `min-height` instead. |
| All spacing in multiples of 8px | Ensures visual consistency. Padding and margin values must be 8, 16, 24, 32, 40, 48, etc. |
| No `color_scheme` in schema | `color_scheme` is not a valid Shopify schema setting type and will cause errors in the theme editor. |
| Schema settings grouped by component | Settings in the Shopify Theme Editor must be grouped logically (e.g. "Image Settings", "Text Settings"), not sorted alphabetically. |
| JS only when genuinely needed | Don't create a `.js` file for a section that has no interactive behavior. Empty JS files waste bandwidth. |
| Images via Liquid filter | Always use `{{ image | image_url: width: 800 | image_tag }}` — never raw `<img src="">` — so Shopify's CDN, lazy loading, and responsive image handling work correctly. |
| Accessibility requirements | Every image must have an `alt` attribute. Interactive elements need `aria-label`. Use semantic HTML5 elements. |

### Versioning the Rules
The system prompt file is versioned in its filename: `shopify-liquid-master-prompt-v1_4.md`. When rules change:
1. Rename the file incrementing the version (e.g. `v1_5`)
2. Update the `SYSTEM_PROMPT_VERSION` environment variable
3. New jobs use the new rules; old jobs are tagged with the version that generated them

---

## 🌐 Feature 15 — Full REST & WebSocket API

### What It Is
The backend exposes a complete, documented HTTP API that any frontend (or external tool) can call. Every feature in the UI is powered by these API calls.

### Generation & Job Management

| Method | Endpoint | What It Does |
|---|---|---|
| `POST` | `/generate` | Starts a new generation job. Accepts images + prompt. Returns `job_id`. |
| `GET` | `/jobs` | Lists all jobs with status and cost summary. |
| `GET` | `/jobs/{job_id}` | Returns full details for one job. |
| `GET` | `/jobs/{job_id}/files` | Returns all file contents for the code editor to load. |
| `GET` | `/jobs/{job_id}/download/model` | Downloads the original AI-generated ZIP. |
| `GET` | `/jobs/{job_id}/download/user` | Downloads the user-edited ZIP. |
| `DELETE` | `/jobs/{job_id}` | Permanently deletes a job and all its files. |

### Feedback & Training

| Method | Endpoint | What It Does |
|---|---|---|
| `POST` | `/jobs/{job_id}/save-to-model` | Saves edited files, computes diff, embeds in Vector DB. |
| `POST` | `/jobs/{job_id}/upload` | Accepts an external ZIP as the user-edited version. |

### Cost Tracking

| Method | Endpoint | What It Does |
|---|---|---|
| `GET` | `/cost/summary` | All-time spending totals by AI provider. |
| `GET` | `/cost/jobs` | Per-job cost list. |
| `GET` | `/jobs/{job_id}/cost` | Detailed step-by-step cost breakdown for one job. |

### Real-Time

| Type | Endpoint | What It Does |
|---|---|---|
| `WebSocket` | `/ws/jobs/{job_id}/progress` | Streams live progress updates and cost during generation. |

---

## 🧩 How All Features Connect Together

```
User opens the app
    │
    ▼
[Feature 1] VS Code-Style IDE loads — 3 panels appear
    │
    ▼
[Feature 2] AI Agent guides user through upload flow
    │  ↓ User uploads component image
    │  ↓ User uploads section image (optional)
    │  ↓ User types customization instructions
    │
    ▼
[Feature 15] POST /generate is called
    │
    ▼
[Feature 9] WebSocket opens — live progress starts streaming to browser
    │
    ▼
[Feature 3] Multi-step AI pipeline runs:
    ├── Step 1: [Feature 3.2] GPT-4o analyzes images → Markdown description
    ├── Step 2: [Feature 11] Vector DB queried → past corrections retrieved
    ├── Step 3: [Feature 3.4] Claude writes all code files
    ├── Step 4: [Feature 3.5] ZIP is packaged (immutable model_zip)
    └── Step 5: [Feature 10 + 12] Files saved to S3, metadata to PostgreSQL
    │
    ▼
[Feature 9] WebSocket "complete" message fires
    │
    ▼
[Feature 4] Files load into Monaco Code Editor
[Feature 5] Live Preview renders immediately
[Feature 7] Cost summary appears in right panel
    │
    ▼
User edits code in [Feature 4] Monaco Editor
    │
    ▼
[Feature 5] Preview auto-refreshes on every Ctrl+S
    │
    ▼
User clicks "Save to Model"
    │
    ▼
[Feature 6] Diff computed → embedded in [Feature 11] Vector DB
            → User ZIP saved to [Feature 10] File Storage
    │
    ▼
Next job with similar section type:
[Feature 11] Vector DB returns past corrections → Claude gets smarter inputs
    │
    ▼
Better code generated automatically 🎉
```

---

## ⚙️ Tech Stack Summary

| Layer | Technology | Purpose |
|---|---|---|
| Frontend UI | React + TypeScript | The IDE layout, chat, editor, preview |
| Code Editor | Monaco Editor | VS Code engine in the browser |
| Liquid Renderer | LiquidJS | Client-side Liquid rendering for live preview |
| Backend | Python FastAPI | API server, pipeline orchestration |
| Real-time | WebSockets | Live progress and cost streaming |
| Image Analysis | GPT-4o Vision (OpenAI) | Screenshot → structured description |
| Code Generation | Claude Sonnet (Anthropic) | Liquid/CSS/JS/JSON generation |
| Embeddings | text-embedding-3-small (OpenAI) | Diff → vector for similarity search |
| Vector Database | Pinecone or pgvector | Similarity search over past corrections |
| File Storage | AWS S3 or Cloudflare R2 | Image and ZIP blob storage |
| Metadata Database | PostgreSQL | Job records, cost logs |
| DB Migrations | Alembic | Schema versioning |
| ZIP Handling | Python `zipfile` | ZIP creation and extraction |

---

*Document version: 1.0 — Covers Shopify Liquid Generator v2.0 | Last updated: May 2026*
