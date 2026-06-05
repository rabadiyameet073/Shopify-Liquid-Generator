# Shopify Liquid Generator v3.0

## Complete End-to-End Workflow Architecture

---

# Overview

Shopify Liquid Generator v3.0 transforms uploaded UI screenshots and user prompts into production-ready Shopify Liquid sections while continuously learning from user edits.

The system consists of four major workflows:

1. New Generation Flow
2. IDE Editing Flow
3. AI Editor Assistant Flow
4. Save-To-Model Learning Flow

---

# Flow A — New Generation

## Step 1 — Job Creation

### User Actions

* Upload Component Image
* Upload Section Image (Optional)
* Enter Prompt
* Click Generate

### Backend

Create:

```json
{
  "job_id": "uuid",
  "status": "processing",
  "created_at": "timestamp"
}
```

Store inside:

```text
jobs
```

---

## Step 2 — Image Description Generation

### Inputs

* Component Image
* Section Image
* Image Analysis System Prompt

### Model

```text
GPT-4o Vision
```

### Output

```text
description.md
```

Generated Data:

```json
{
  "layout_type": "split-layout",
  "section_type": "hero",
  "design_pattern": "marketing-banner"
}
```

Store:

```text
jobs.image_description
```

---

## Step 3 — Auto Tag Generation

### Service

```text
tag_service.py
```

### Input

```text
image_description
user_prompt
```

### Process

1. Create embedding
2. Analyze content
3. Generate tags

### Example

```json
[
  "hero",
  "banner",
  "dark-theme",
  "cta",
  "split-layout"
]
```

Store:

```text
jobs.tags
```

---

## Step 4 — Vector Context Retrieval

### Input

```text
image_description
user_prompt
tags
```

### Process

Generate embedding and search pgVector.

Retrieve:

```text
Top 5 Similar Improvements
```

Example:

```text
Use min-height instead of height
Use CSS variables
Use responsive spacing
```

Output:

```text
vector_context
```

---

## Step 5 — Code Generation

### Context Bundle

```text
system_prompt
image_description
user_prompt
tags
vector_context
```

### Model

```text
Claude Sonnet
```

### Output Files

```text
sections/section-name.liquid
assets/section-name.css
assets/section-name.js
schema/section-name.json
meta/tags.json
meta/description.md
```

---

## Step 6 — ZIP Creation

Create folder structure:

```text
generated_files/
│
├── sections/
├── assets/
├── schema/
└── meta/
```

Generate:

```text
model.zip
```

---

## Step 7 — Immutable Storage

Store:

```text
/generated/{job_id}/model.zip
```

Rules:

* Immutable
* Never overwrite
* Original AI output preserved forever

---

## Step 8 — Open IDE Automatically

Frontend redirects:

```text
Landing Page
     ↓
IDE Page
```

Load files from:

```text
model.zip
```

Populate:

```text
Monaco Editor
```

---

# Flow B — IDE Editing

## Monaco Editor

User can edit:

```text
Liquid
CSS
JavaScript
Schema
```

---

## Save Event

```text
Ctrl + S
```

Updates:

```text
Frontend File State
```

Then:

```text
Preview Refresh
```

---

## Live Preview

Render:

```text
LiquidJS
Mock Shopify Context
Generated CSS
Generated JS
```

Supports:

```text
Desktop
Tablet
Mobile
```

---

# Flow C — AI Editor Assistant

## New Panel

```text
AI Code Assistant
```

---

## Technology

```python
LangChain
ChatOpenAI
```

Service:

```python
editor_chat_service.py
```

---

## Inputs

```text
Current Files
Selected File
Chat Instruction
```

Example:

```text
Make button more rounded
```

---

## Agent Receives

```text
Liquid
CSS
JS
Schema
```

---

## Agent Response

```json
{
  "files": {
    "hero.css": "updated css"
  }
}
```

---

## Frontend Actions

Apply Patch

```text
Update Monaco
```

Update Preview

```text
Live Refresh
```

Behavior similar to:

```text
Cursor
Windsurf
VSCode AI
```

---

# Flow D — Save To Model

## Step 1 — Fetch Original ZIP

Retrieve:

```text
/generated/{job_id}/model.zip
```

---

## Step 2 — Collect Edited Files

Current editor state:

```text
liquid
css
js
schema
```

---

## Step 3 — Diff Generation

Service:

```python
diff_service.py
```

Example:

```diff
-height:400px
+min-height:400px
```

---

## Step 4 — Improvement Summary

LLM generates:

```text
What changed?
Why changed?
```

Output:

```text
Responsive improvements
Schema enhancements
Accessibility improvements
```

---

## Step 5 — Create User ZIP

Generate:

```text
user.zip
```

Store:

```text
/edited/{job_id}/user.zip
```

Rules:

* Mutable
* Can overwrite previous user version

---

## Step 6 — Chunk Improvements

Service:

```python
chunk_service.py
```

Chunk Sources:

```text
Diff
Prompt
Description
Tags
Improvement Summary
```

Example:

```text
Chunk 1
Hero Responsive Improvements

Chunk 2
Button Schema Enhancements
```

---

## Step 7 — Embedding Generation

Model:

```text
text-embedding-3-small
```

Generate embedding for every chunk.

Store:

```text
pgVector
```

Metadata:

```json
{
  "job_id": "",
  "tag": "hero",
  "section_type": "hero",
  "prompt": "",
  "improvement_summary": ""
}
```

---

# Database Design

## jobs

```sql
job_id
status
prompt
description
image_description
tags
created_at
updated_at
```

---

## job_files

```sql
id
job_id
file_name
file_type
content
version
created_at
```

---

## job_tags

```sql
id
job_id
tag
score
```

---

## improvement_chunks

```sql
id
job_id
chunk_text
embedding
tag
created_at
```

---

## editor_chat_history

```sql
id
job_id
message
role
created_at
```

---

# Storage Structure

```text
S3 / R2

/generated/
    └── job_id/
          └── model.zip

/edited/
    └── job_id/
          └── user.zip

/images/
    └── job_id/
          ├── component.png
          └── section.png
```

---

# Complete User Journey

```text
Landing Page
      ↓
Upload Images
      ↓
Enter Prompt
      ↓
Generate
      ↓
GPT-4o Description
      ↓
Auto Tags
      ↓
Vector Retrieval
      ↓
Claude Generation
      ↓
ZIP Creation
      ↓
Immutable Storage
      ↓
Open IDE
      ↓
Edit Files
      ↓
Live Preview
      ↓
AI Code Assistant
      ↓
Save To Model
      ↓
Diff Generation
      ↓
Chunking
      ↓
Embeddings
      ↓
pgVector Storage
      ↓
Future Jobs Learn From Improvements
```

---

# Recommended Build Order

## Phase 1 — Foundation

1. PostgreSQL Database
2. pgVector
3. S3 / R2 Storage
4. FastAPI Backend

---

## Phase 2 — Generation Engine

5. Image Description Service
6. Tag Generation Service
7. Vector Retrieval Service
8. Claude Generation Service
9. ZIP Creation Service

---

## Phase 3 — IDE

10. Monaco Editor
11. File Explorer
12. Live Preview
13. Job History

---

## Phase 4 — AI Editing

14. LangChain Assistant
15. Editor Chat
16. File Patch System

---

## Phase 5 — Learning System

17. Save To Model
18. Diff Service
19. Chunk Service
20. Embedding Service
21. Continuous Learning Pipeline

---

# End Goal

A self-improving Shopify Liquid IDE where:

* Users upload screenshots
* AI generates production-ready code
* Users edit inside a VSCode-like environment
* AI assists editing
* Changes are learned automatically
* Future generations improve continuously through Vector RAG learning
