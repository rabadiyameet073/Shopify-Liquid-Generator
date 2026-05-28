

## 🔥 THE PROMPT (Copy everything between the lines)

---

Create a detailed, professional, full-system architecture and flow diagram for the following AI-powered web application. The diagram should be clean, color-coded by layer, and include every component and data flow described below.

---

### APPLICATION NAME
**Shopify Liquid Generator** — An AI-powered tool that converts UI screenshots into production-ready Shopify theme section files (Liquid, CSS, JS, Schema).

---

### SYSTEM LAYERS (use distinct colors for each layer)

**Layer 1 — FRONTEND (color: blue)**
A single-page web application with 3 sections:
- Section A: Image Upload Area + Upload Button (accepts PNG/JPG/WEBP)
- Section B: User Prompt Text Area + Generate Button → triggers pipeline → system assigns a unique Job ID per request
- Section C: History Table — each row shows: Task Name/Tag | Download Button (model ZIP) | Upload Button (user improved ZIP)

**Layer 2 — BACKEND / API (color: orange or coral)**
Built with FastAPI (Python). Handles two main flows:

FLOW 1 — Generation Flow:
  Step 1: Receive image + user_prompt → assign Job ID (UUID)
  Step 2: Send image to ChatGPT GPT-4o Vision API → receive image_description.md (detailed layout, div structure, visual details)
  Step 3: Combine 4 inputs into model context:
    - image_description.md (from Step 2)
    - user_prompt (from frontend)
    - system_prompt (shopify-liquid-master-prompt MD file — contains all Shopify Liquid rules)
    - vector_context (retrieved from Vector DB based on similar past jobs, if exists)
  Step 4: Send combined context to Claude API (or Codex API) → receive generated code files: .liquid + .css + .js + schema.json
  Step 5: Package all files into a ZIP with tags and description metadata
  Step 6: Return ZIP to frontend + save everything to databases

FLOW 2 — Upload/Feedback Flow:
  Step 1: User downloads model ZIP, manually improves files, re-uploads improved ZIP
  Step 2: Backend receives improved ZIP → stores separately from model ZIP (never overwrites model output)
  Step 3: Compute diff between model ZIP and user-uploaded ZIP
  Step 4: Embed the diff → store in Vector DB with tags for future retrieval

**Layer 3 — AI MODELS (color: purple)**
- Model A: OpenAI GPT-4o Vision — image → markdown description
- Model B: Anthropic Claude API or OpenAI Codex API — multi-input context → Shopify code files
- Embeddings: OpenAI text-embedding-3-small — used for vectorizing user upload diffs

**Layer 4 — DATABASES (color: green)**
Three separate stores, all keyed by Job ID:

DB 1 — File Storage (S3 / Cloudflare R2):
  - job_id (PK)
  - original_image (blob)
  - model_zip (blob) ← NEVER overwritten after creation
  - user_zip (blob) ← overwritten only when user uploads again

DB 2 — Metadata Database (PostgreSQL):
  - job_id (PK)
  - tags (array)
  - description (text)
  - user_prompt (text)
  - image_description (text)
  - status (pending / processing / done / failed)
  - created_at, updated_at

DB 3 — Vector Database (Pinecone / pgvector):
  - job_id (reference)
  - embedding vector (from user-upload diff)
  - tags (for similarity search)
  - improvement context (what changed between model output and user upload)

---

### KEY DATA FLOWS TO SHOW AS ARROWS

1. User uploads image → Frontend → FastAPI /generate endpoint
2. FastAPI → GPT-4o Vision API → returns image_description.md
3. FastAPI builds context (image_desc + user_prompt + system_prompt + vector_context) → Claude/Codex API
4. Claude/Codex → returns .liquid + .css + .js + schema files → FastAPI packages as ZIP
5. FastAPI → returns ZIP to Frontend (download button)
6. FastAPI → saves image + model_zip to File Storage DB
7. FastAPI → saves metadata (tags, description, prompt) to Metadata DB
8. User downloads ZIP → modifies files → uploads improved ZIP via Upload button
9. FastAPI receives improved ZIP → stores as user_zip (separate from model_zip) → computes diff → embeds → saves to Vector DB
10. On next generation: Vector DB → retrieves similar past embeddings → injected as vector_context into Step 3 above (feedback loop arrow)

---

### STORAGE RULES (show as a callout/note box)
- Model ZIP: created once, NEVER overwritten, always preserved
- User ZIP: can be replaced on re-upload, but never touches model ZIP
- Both stored under same Job ID in separate fields
- Vector DB learns from every user upload over time

---

### DIAGRAM STYLE REQUIREMENTS
- Use a layered / swimlane layout (top = frontend, middle = backend + AI models, bottom = databases)
- Color-code each layer clearly
- Show all arrows with direction and label what data flows on each arrow
- Group the 3 databases together at the bottom with clear labels
- Highlight the feedback loop (user upload → vector DB → next generation context) with a dashed arrow in a different color (e.g. red or teal)
- Add a legend for the colors
- Show Job ID as a key that connects all three databases
- Mark the "model ZIP never overwritten" rule as a lock icon or red note on that storage field
- Make it readable at A3/poster size

---

### OPTIONAL: ALSO GENERATE A MERMAID VERSION

```
flowchart TD
  subgraph FRONTEND["🖥️ Frontend"]
    A[Image Upload] --> B[Generate Button]
    B --> C{Job ID Assigned}
    D[History Section]
    D --> E[⬇️ Download Model ZIP]
    D --> F[⬆️ Upload Improved ZIP]
  end

  subgraph BACKEND["⚙️ FastAPI Backend"]
    G[/generate endpoint] --> H[GPT-4o Vision]
    H --> I[image_description.md]
    I --> J[Build Context]
    K[User Prompt] --> J
    L[System Prompt MD] --> J
    M[Vector Context] --> J
    J --> N[Claude / Codex API]
    N --> O[.liquid + .css + .js + schema]
    O --> P[Create ZIP]
    P --> Q[Return to Frontend]
  end

  subgraph DATABASES["🗄️ Databases"]
    R[(File Storage\nmodel_zip / user_zip / image)]
    S[(Metadata DB\ntags / prompt / description)]
    T[(Vector DB\nembeddings / diffs)]
  end

  C --> G
  Q --> D
  P --> R
  P --> S
  F --> R
  F -.->|diff embed| T
  T -.->|similar context| M
```
