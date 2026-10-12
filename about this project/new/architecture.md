# Shopify Liquid Generator — Final Architecture

The system is built on **5 layers**, all linked by a single shared key: `job_id` (UUID).

---

## 1. High-Level Flow — How Data Moves Through the System

This shows the **OS as the central processing hub**. Every piece of data passes through the OS before reaching any other store.

```mermaid
flowchart LR
    User["👤 User"] -->|"Uploads files + prompt"| React["⚛️ React Frontend"]
    React -->|"POST FormData"| API["⚡ FastAPI"]
    API -->|"os.makedirs + shutil.copyfileobj"| OS["📂 OS File System
    Storage/Jobs/job_id/
    input · extracted
    model_output · diff_workspace"]
    OS -->|"boto3.upload_file"| S3["☁️ S3 / R2
    model_zip · user_zip
    images"]
    OS -->|"Read files for LLM"| LC["🦜 LangChain
    Orchestration Layer"]
    LC -->|"Invoke dynamic models"| LLM["🤖 LLMs & Embeddings
    GPT-4o / Claude / Gemini"]
    LLM -->|"Generated code"| OS
    OS -->|"difflib.unified_diff"| DIFF["📊 Diff Engine"]
    DIFF -->|"Embedding"| VDB["🧠 Vector DB
    liquid_improvements"]
    API -->|"INSERT/UPDATE"| DB["🗄️ PostgreSQL
    jobs + cost_logs"]
    S3 -->|"Download for diff"| OS
    React -->|"Poll status"| DB

    style OS fill:#9b59b6,stroke:#fff,stroke-width:3px,color:#fff
    style S3 fill:#e74c3c,stroke:#fff,stroke-width:2px,color:#fff
    style DB fill:#2ecc71,stroke:#fff,stroke-width:2px,color:#fff
    style VDB fill:#3498db,stroke:#fff,stroke-width:2px,color:#fff
    style LC fill:#f39c12,stroke:#fff,stroke-width:2px,color:#fff
    style LLM fill:#e67e22,stroke:#fff,stroke-width:2px,color:#fff
```

> [!IMPORTANT]
> **The OS is the center of everything.** Files are never sent directly from React to S3. They always land on the OS disk first, get processed, and then get uploaded to S3. Similarly, for diffing, files are downloaded from S3 back to the OS.

---

## 2. All Five Layers — Detailed View

```mermaid
flowchart TB
    KEY["🔑 job_id UUID — Shared Primary Key"]

    subgraph S0 ["📂 Layer 0: OS Local File System"]
        OS_IN["input/ — raw uploads"]
        OS_EX["extracted/ — unzipped files"]
        OS_OUT["model_output/ — generated Liquid"]
        OS_DIFF["diff_workspace/ — comparison area"]
    end

    subgraph S1 ["☁️ Store 1: Cloud File Storage - S3/R2"]
        S3_IMG["component_image + section_image"]
        S3_MODEL["model_zip.zip — IMMUTABLE"]
        S3_USER["user_zip.zip — OVERWRITABLE"]
    end

    subgraph S2 ["🗄️ Store 2: Metadata DB - PostgreSQL"]
        DB_JOBS["jobs table — status, prompt, tokens, cost"]
    end

    subgraph S3DB ["🧠 Store 3: Vector DB - Pinecone/pgvector"]
        VDB_IMP["liquid_improvements — embeddings + diff_text"]
    end

    subgraph S4 ["💰 Store 4: Cost Log DB - PostgreSQL"]
        COST["cost_logs — per-API-call billing"]
    end

    KEY -.-> S0
    KEY -.-> S1
    KEY -.-> S2
    KEY -.-> S3DB
    KEY -.-> S4

    OS_IN -->|"shutil saves uploads"| OS_IN
    OS_IN -->|"zipfile.extractall"| OS_EX
    OS_EX -->|"LLM reads + generates"| OS_OUT
    OS_OUT -->|"zipfile.write → boto3.upload"| S3_MODEL
    S3_MODEL -->|"Copy as initial version"| S3_USER
    OS_IN -->|"boto3.upload_file"| S3_IMG

    S3_MODEL -->|"boto3.download for diff"| OS_DIFF
    S3_USER -->|"boto3.download for diff"| OS_DIFF
    OS_DIFF -->|"difflib → embedding"| VDB_IMP

    style S0 fill:#1a1a2e,stroke:#9b59b6,stroke-width:3px,color:#fff
    style S1 fill:#1a1a2e,stroke:#e74c3c,stroke-width:3px,color:#fff
    style S2 fill:#1a1a2e,stroke:#2ecc71,stroke-width:3px,color:#fff
    style S3DB fill:#1a1a2e,stroke:#3498db,stroke-width:3px,color:#fff
    style S4 fill:#1a1a2e,stroke:#f39c12,stroke-width:3px,color:#fff
```

---

## 3. Layer 0 — OS Local File System (Server Disk)

This is the **staging area** on your FastAPI server. Files land here first before they go anywhere else. The OS creates real directories using Python's `os.makedirs()` and `pathlib`.

### Why Do You Need a Local Layer?

| Reason | Explanation |
|---|---|
| **You can't unzip a file inside S3** | S3 is object storage, not a file system. You must download/receive the ZIP locally, extract it, then upload the individual files. |
| **LLM needs local file access** | When generating Liquid code, the background worker reads files from disk. |
| **Diffing requires local extraction** | To compare `model_zip` vs `user_zip`, you must extract both ZIPs to local directories and run `difflib` file by file. |
| **Temporary workspace** | After processing is done and files are uploaded to S3, the local directory can be cleaned up to save disk space. |

### Local Directory Structure (Per Job)

```text
Storage/                          ← Base directory on your server
└── Jobs/                         ← All jobs live here
    └── {job_id}/                 ← Created by os.makedirs() when job starts
        ├── input/                ← Raw uploaded files land here
        │   ├── component_image.png
        │   ├── section_image.jpg
        │   └── uploaded.zip      ← The user's ZIP (if they upload one)
        │
        ├── extracted/            ← ZIP contents extracted here
        │   ├── header.liquid
        │   ├── footer.liquid
        │   └── assets/
        │       └── style.css
        │
        ├── model_output/         ← AI-generated Liquid files (before zipping)
        │   ├── sections/
        │   │   └── hero.liquid
        │   ├── snippets/
        │   │   └── card.liquid
        │   └── assets/
        │       └── theme.css
        │
        └── diff_workspace/       ← Used during the diff phase
            ├── model_extracted/  ← model_zip.zip extracted here
            │   └── ...
            └── user_extracted/   ← user_zip.zip extracted here
                └── ...
```

### Python Code — How the OS Creates These Directories

```python
import os
import uuid
from pathlib import Path

BASE_STORAGE = Path("Storage/Jobs")

def create_job_directories(job_id: str) -> dict:
    """
    Creates all local directories for a new job.
    Called immediately after generating the job_id.
    """
    job_root = BASE_STORAGE / job_id

    # Define all subdirectories
    dirs = {
        "root":            job_root,
        "input":           job_root / "input",
        "extracted":       job_root / "extracted",
        "model_output":    job_root / "model_output",
        "diff_workspace":  job_root / "diff_workspace",
        "model_extracted": job_root / "diff_workspace" / "model_extracted",
        "user_extracted":  job_root / "diff_workspace" / "user_extracted",
    }

    # Create every directory (exist_ok=True prevents errors)
    for name, path in dirs.items():
        os.makedirs(path, exist_ok=True)
        print(f"✅ Created: {path}")

    return dirs
```

### Lifecycle of the Local Directory

```mermaid
stateDiagram-v2
    [*] --> Created: os.makedirs() on job creation
    Created --> FilesReceived: User uploads land in input/
    FilesReceived --> Extracted: ZIP extracted to extracted/
    Extracted --> Generated: LLM writes Liquid to model_output/
    Generated --> Zipped: model_output/ packaged into model_zip.zip
    Zipped --> UploadedToS3: model_zip.zip and user_zip.zip sent to S3
    UploadedToS3 --> DiffPhase: Later - both ZIPs re-downloaded for diffing
    DiffPhase --> Cleanup: shutil.rmtree() deletes the job folder
    Cleanup --> [*]

    note right of Cleanup
        Cleanup is OPTIONAL.
        Keep files if you want
        fast re-processing without
        re-downloading from S3.
    end note
```

---

## 3. The Relationship Between OS (Local) ↔ S3 (Cloud)

This diagram shows exactly when files move between your server's disk and S3.

```mermaid
flowchart LR
    subgraph LOCAL ["📂 OS Local Disk (FastAPI Server)"]
        L1["input/component_image.png"]
        L2["input/uploaded.zip"]
        L3["extracted/header.liquid"]
        L4["model_output/hero.liquid"]
        L5["model_zip.zip (packaged)"]
        L6["diff_workspace/"]
    end

    subgraph S3 ["☁️ S3 / R2 Cloud"]
        R1["jobs/{id}/component_image.png"]
        R2["jobs/{id}/model_zip.zip 🔒"]
        R3["jobs/{id}/user_zip.zip ✏️"]
    end

    L1 -->|"Upload to S3 (boto3)"| R1
    L5 -->|"Upload to S3 (boto3)"| R2
    L5 -->|"Copy as initial user_zip"| R3

    R2 -->|"Download for diffing"| L6
    R3 -->|"Download for diffing"| L6

    L2 -->|"zipfile.extractall()"| L3
    L4 -->|"zipfile.write()"| L5

    style LOCAL fill:#2d1b69,stroke:#9b59b6,stroke-width:2px,color:#fff
    style S3 fill:#1a1a2e,stroke:#e74c3c,stroke-width:2px,color:#fff
```

### Key Operations & The Python Modules Used

| Operation | Direction | Python Module | What Happens |
|---|---|---|---|
| **Save uploaded file to disk** | React → OS | `shutil.copyfileobj()` | FastAPI receives `UploadFile`, writes bytes to `input/` |
| **Extract ZIP on disk** | OS → OS | `zipfile.ZipFile.extractall()` | Unzips `input/uploaded.zip` into `extracted/` |
| **Package output into ZIP** | OS → OS | `zipfile.ZipFile.write()` | Bundles all files in `model_output/` into `model_zip.zip` |
| **Upload file to S3** | OS → S3 | `boto3.client('s3').upload_file()` | Sends `model_zip.zip` from disk to the S3 bucket |
| **Download file from S3** | S3 → OS | `boto3.client('s3').download_file()` | Pulls `model_zip.zip` and `user_zip.zip` back to `diff_workspace/` for comparison |
| **Delete local folder** | OS | `shutil.rmtree()` | Cleans up the entire `Storage/Jobs/{job_id}/` directory after S3 upload is confirmed |

---

## 4. Store 1 — Cloud File Storage (S3 / Cloudflare R2)

Each job gets its own prefix (folder) in the bucket: `jobs/{job_id}/`

### Folder Structure

```text
s3://your-bucket/jobs/{job_id}/
├── component_image.png       ← Reference image of the UI component
├── section_image.jpg         ← Screenshot of the Shopify section (if provided)
├── model_zip.zip             ← 🔒 IMMUTABLE — System-generated Liquid output
└── user_zip.zip              ← ✏️ OVERWRITABLE — User's modified version
```

### File Rules

| File | Mutability | Who Creates It | Purpose |
|---|---|---|---|
| `component_image.{ext}` | Read-only after upload | User uploads | The reference design image the AI uses to understand the desired UI |
| `section_image.{ext}` | Read-only after upload | User uploads (optional) | A screenshot of an existing Shopify section for context |
| `model_zip.zip` | 🔒 **IMMUTABLE** — Write once, never overwrite | System (Background Worker) | The AI-generated Liquid theme files. This is the "original output" and must never change so it can always be used as the baseline for diffing |
| `user_zip.zip` | ✏️ **OVERWRITABLE** — Can be re-uploaded | User | The user's modified version of the Liquid files. Every time the user makes changes and re-uploads, this file is replaced. The diff between `model_zip` and `user_zip` feeds the Vector DB |

> [!IMPORTANT]
> **Why is `model_zip.zip` immutable?** Because it is the baseline. If you ever overwrite it, you lose the ability to calculate "what did the user change?" The diff is always: `model_zip` (original) vs `user_zip` (modified).

---

## 5. Store 2 — Metadata DB (PostgreSQL — `jobs` table)

This is your existing table with 12 columns. It stores all metadata about the job.

### Column-by-Column Explanation

| # | Column | Type | Nullable | Purpose |
|---|---|---|---|---|
| 1 | `job_id` | `uuid` | **PK** | The unique identifier. Used as the folder name in S3 and the foreign key in all other stores. |
| 2 | `tags` | `text[]` | Yes | An array of labels for categorization (e.g., `["header", "dark-theme", "carousel"]`). Useful for filtering jobs in the UI and for grouping similar jobs. |
| 3 | `description` | `text` | Yes | A short human-readable summary of the job (e.g., *"Product page with image carousel and reviews"*). Displayed in the jobs list UI. |
| 4 | `user_prompt` | `text` | No | The exact raw prompt the user typed (e.g., *"Create a hero banner with gradient overlay and CTA button"*). This is sent directly to the LLM as input. |
| 5 | `image_description` | `text` | Yes | A textual description of the uploaded images. Could be written by the user or auto-generated by a vision model (e.g., GPT-4 Vision). Helps the LLM understand what the images contain. |
| 6 | `section_image_provided` | `boolean` | No | `true` if the user uploaded a `section_image`. Your backend uses this flag to decide whether to include image analysis in the LLM pipeline. |
| 7 | `status` | `job_status` (enum) | No | The current state of the job. Your FastAPI code updates this as the job progresses through each phase. |
| 8 | `total_cost_usd` | `numeric(12,6)` | Yes | The cumulative dollar cost of all LLM API calls for this job. Calculated by summing all rows in `cost_logs` for this `job_id`. The `(12,6)` format supports values like `0.004500`. |
| 9 | `total_tokens` | `integer` | Yes | Total tokens consumed across all LLM calls (input + output). Useful for monitoring usage and setting per-job limits. |
| 10 | `system_prompt_version` | `character varying` | Yes | Which version of your system prompt was used (e.g., `"v3.1"`). Critical for debugging — if output quality drops, you can trace which prompt version caused it. |
| 11 | `created_at` | `timestamp` | No | When the job was first created (set once, never changes). |
| 12 | `updated_at` | `timestamp` | No | When the job was last modified. Updated every time `status` changes, files are re-uploaded, or costs are recalculated. |

### Status Enum Values

```mermaid
stateDiagram-v2
    [*] --> PENDING: Job created, files uploaded
    PENDING --> PROCESSING: Background worker picks up job
    PROCESSING --> COMPLETED: Liquid files generated successfully
    PROCESSING --> FAILED: Error during generation
    FAILED --> PROCESSING: User retries the job
    COMPLETED --> [*]
```

---

## 6. Store 3 — Vector DB (Pinecone / pgvector — `liquid_improvements`)

This is where the **intelligence** lives. Every time a user modifies `user_zip.zip`, the system calculates the diff against `model_zip.zip` and stores the embedding here.

### Column-by-Column Explanation

| # | Column | Type | Purpose |
|---|---|---|---|
| 1 | `id` | `uuid / serial` | Primary key for this specific improvement record |
| 2 | `job_id` | `uuid` (FK) | Links back to the `jobs` table. Multiple improvements can exist per job (one per file changed). |
| 3 | `embedding` | `vector(1536)` | The 1536-dimensional float array generated by the embedding model (e.g., OpenAI `text-embedding-3-small`). This is what gets searched when querying for "similar corrections". |
| 4 | `tags` | `text[]` | Labels for this specific improvement (e.g., `["css-fix", "responsive", "header"]`). Used to filter search results. |
| 5 | `improvement_notes` | `text` | A human-readable summary of what was improved (e.g., *"Fixed mobile breakpoint in hero section, added missing alt text"*). Shown in the UI when browsing past improvements. |
| 6 | `diff_text` | `text` | The raw unified diff string (the `+` and `-` lines). Stored alongside the embedding so you can display the exact code changes without re-computing them. |
| 7 | `prompt_version` | `text` | Which system prompt version generated the **original** `model_zip`. Helps correlate: "Prompt v2.1 consistently needed header fixes." |

### How the Top-3 Correction Query Works

```mermaid
flowchart LR
    A["New job starts"] --> B["Embed the user_prompt"]
    B --> C["Query Vector DB:
    'Find top-3 most similar
    past improvements'"]
    C --> D["Result: 3 diff_text entries
    showing common corrections"]
    D --> E["Inject into LLM system prompt:
    'Avoid these past mistakes...'"]
    E --> F["LLM generates BETTER
    model_zip.zip this time"]

    style C fill:#3498db,color:#fff
    style F fill:#2ecc71,color:#fff
```

> [!TIP]
> This is a **self-improving loop**. Every time a user corrects the AI's output, those corrections make future outputs better. The more jobs you process, the smarter your system gets.

---

## 7. Store 4 — Cost Log DB (PostgreSQL — `cost_logs`)

A detailed ledger of every single LLM API call. One row is written **after each API call** during a job's lifecycle.

### Column-by-Column Explanation

| # | Column | Type | Purpose |
|---|---|---|---|
| 1 | `log_id` | `serial / uuid` | **PK.** Unique identifier for this log entry. |
| 2 | `job_id` | `uuid` (FK) | Links to the `jobs` table. A single job can have 5-10+ cost log entries (one per LLM call). |
| 3 | `step` | `enum` | Which phase of the pipeline made this call. Example values: `IMAGE_ANALYSIS`, `LIQUID_GENERATION`, `CODE_REVIEW`, `DIFF_EMBEDDING`. |
| 4 | `model` | `text` | Which LLM model was used (e.g., `"gpt-4o"`, `"claude-sonnet-4"`, `"text-embedding-3-small"`). Important because different models have different costs per token. |
| 5 | `input_tokens` | `integer` | Number of tokens in the request (prompt + images). |
| 6 | `output_tokens` | `integer` | Number of tokens in the LLM's response. |
| 7 | `cost_usd` | `numeric(12,6)` | The dollar cost of **this specific call**. Calculated as: `(input_tokens × input_price) + (output_tokens × output_price)`. |
| 8 | `recorded_at` | `timestamp` | When this API call was made. |

### Example Data

| log_id | job_id | step | model | input_tokens | output_tokens | cost_usd | recorded_at |
|---|---|---|---|---|---|---|---|
| 1 | c8f2... | `IMAGE_ANALYSIS` | gpt-4o | 1200 | 350 | 0.008500 | 2026-06-01 10:00:01 |
| 2 | c8f2... | `LIQUID_GENERATION` | gpt-4o | 3500 | 2800 | 0.042000 | 2026-06-01 10:00:05 |
| 3 | c8f2... | `CODE_REVIEW` | gpt-4o | 4200 | 800 | 0.025000 | 2026-06-01 10:00:09 |
| 4 | c8f2... | `DIFF_EMBEDDING` | text-embedding-3-small | 600 | 0 | 0.000060 | 2026-06-01 10:01:00 |

> After all steps complete, your worker sums up: `total_cost_usd = 0.0755` and `total_tokens = 13450`, then updates the `jobs` table.

---

## 8. Complete Data Flow — End to End (with OS Layer)

```mermaid
sequenceDiagram
    actor User
    participant React as React Frontend
    participant API as FastAPI
    participant OS as OS File System
    participant S3 as S3 / R2 Cloud
    participant DB as PostgreSQL (jobs)
    participant LLM as LLM (GPT-4o)
    participant VDB as Vector DB
    participant CostDB as PostgreSQL (cost_logs)

    User->>React: 1. Upload image + prompt
    React->>API: 2. POST /api/jobs/upload (FormData)

    Note over API: Generate job_id = uuid4()

    rect rgb(80, 40, 100)
        Note over API,OS: OS Directory Creation Phase
        API->>OS: 3. os.makedirs("Storage/Jobs/{job_id}/input")
        API->>OS: 4. os.makedirs("Storage/Jobs/{job_id}/extracted")
        API->>OS: 5. os.makedirs("Storage/Jobs/{job_id}/model_output")
        API->>OS: 6. os.makedirs("Storage/Jobs/{job_id}/diff_workspace")
    end

    rect rgb(80, 40, 100)
        Note over API,OS: Save Uploaded Files to Disk
        API->>OS: 7. shutil.copyfileobj() → input/component_image.png
        API->>OS: 8. shutil.copyfileobj() → input/section_image.jpg
        API->>OS: 9. shutil.copyfileobj() → input/uploaded.zip
    end

    rect rgb(80, 40, 100)
        Note over API,S3: Upload Raw Files to Cloud
        API->>S3: 10. boto3.upload_file(component_image)
        API->>S3: 11. boto3.upload_file(section_image)
    end

    API->>DB: 12. INSERT into jobs (status=PENDING)
    API-->>React: 13. Return { job_id, status: PENDING }
    API->>API: 14. Trigger BackgroundTask

    Note over API: ── Background Worker Starts ──

    API->>DB: 15. UPDATE status = PROCESSING

    rect rgb(80, 40, 100)
        Note over API,OS: Extract ZIP on Local Disk
        API->>OS: 16. zipfile.extractall() → extracted/
    end

    rect rgb(40, 40, 60)
        Note over API,LLM: Step A: Image Analysis
        API->>OS: 17. Read component_image from input/
        API->>LLM: 18. Send image + "Describe this component"
        LLM-->>API: 19. Return image_description
        API->>CostDB: 20. INSERT cost_log (step=IMAGE_ANALYSIS)
        API->>DB: 21. UPDATE image_description
    end

    rect rgb(40, 40, 60)
        Note over API,VDB: Step B: Query Past Improvements
        API->>VDB: 22. Query top-3 similar corrections
        VDB-->>API: 23. Return 3 diff_text entries
    end

    rect rgb(40, 40, 60)
        Note over API,LLM: Step C: Liquid Generation
        API->>OS: 24. Read extracted files from extracted/
        API->>LLM: 25. Send prompt + image_desc + top-3 corrections
        LLM-->>API: 26. Return generated Liquid code
        API->>OS: 27. Write .liquid files to model_output/
        API->>CostDB: 28. INSERT cost_log (step=LIQUID_GENERATION)
    end

    rect rgb(80, 40, 100)
        Note over API,S3: Step D: Package & Upload to Cloud
        API->>OS: 29. zipfile.write() → create model_zip.zip from model_output/
        API->>S3: 30. Upload model_zip.zip (IMMUTABLE)
        API->>S3: 31. Copy as user_zip.zip (initial version)
    end

    API->>DB: 32. UPDATE status = COMPLETED, total_cost, total_tokens

    rect rgb(80, 40, 100)
        Note over API,OS: Optional Cleanup
        API->>OS: 33. shutil.rmtree("Storage/Jobs/{job_id}") — Free disk space
    end

    API-->>React: 34. Poll returns { status: COMPLETED }

    Note over API: ── Background Worker Ends ──

    User->>React: 35. Downloads model_zip, makes edits locally
    User->>React: 36. Re-uploads modified user_zip.zip
    React->>API: 37. PUT /api/jobs/{job_id}/user-zip

    API->>S3: 38. Overwrite user_zip.zip in cloud

    rect rgb(80, 40, 100)
        Note over API,OS: Step E: Diff Phase — Re-create Local Workspace
        API->>OS: 39. os.makedirs("diff_workspace/model_extracted")
        API->>OS: 40. os.makedirs("diff_workspace/user_extracted")
        API->>S3: 41. Download model_zip.zip → diff_workspace/
        API->>S3: 42. Download user_zip.zip → diff_workspace/
        API->>OS: 43. zipfile.extractall() model → model_extracted/
        API->>OS: 44. zipfile.extractall() user → user_extracted/
        API->>OS: 45. difflib.unified_diff() on each file pair
    end

    rect rgb(40, 60, 40)
        Note over API,VDB: Step F: Embed & Store
        API->>LLM: 46. Embed diff_text
        API->>CostDB: 47. INSERT cost_log (step=DIFF_EMBEDDING)
        API->>VDB: 48. INSERT into liquid_improvements
    end

    rect rgb(80, 40, 100)
        Note over API,OS: Final Cleanup
        API->>OS: 49. shutil.rmtree("diff_workspace/")
    end
```

---

## 9. API Contract (Final)

| Method | Endpoint | Purpose | Writes To |
|---|---|---|---|
| `POST` | `/api/jobs/upload` | Create a new job, upload images | OS, S3, jobs |
| `GET` | `/api/jobs/{job_id}/status` | Poll job progress | — (reads jobs) |
| `GET` | `/api/jobs/{job_id}/download/model-zip` | Download the immutable AI output | — (reads S3) |
| `GET` | `/api/jobs/{job_id}/download/user-zip` | Download the user's current version | — (reads S3) |
| `PUT` | `/api/jobs/{job_id}/user-zip` | Re-upload modified user_zip | OS, S3, Vector DB, cost_logs |
| `GET` | `/api/jobs/{job_id}/diff` | View the diff between model & user zip | — (reads Vector DB) |
| `GET` | `/api/jobs/{job_id}/costs` | View cost breakdown per step | — (reads cost_logs) |
| `GET` | `/api/jobs` | List all jobs (filterable by status, tags) | — (reads jobs) |

---

## 10. Tech Stack (Final)

| Layer | Technology | Store |
|---|---|---|
| Frontend | **React** | — |
| Backend API | **FastAPI** | — |
| OS File System | **Python os, pathlib, shutil, zipfile** | Layer 0 |
| Cloud File Storage | **AWS S3 / Cloudflare R2** (via `boto3`) | Store 1 |
| Metadata DB | **PostgreSQL** (`jobs` table) | Store 2 |
| Vector DB | **Pinecone / pgvector** (`liquid_improvements`) | Store 3 |
| Cost Tracking | **PostgreSQL** (`cost_logs` table) | Store 4 |
| Orchestration Framework | **LangChain** | — |
| LLMs | **GPT-4o / Claude / Google Gemini** | — |
| Embeddings | **text-embedding-3-small / text-embedding-004** | — |
| Diffing | **Python difflib** | — |
| Background Tasks | **FastAPI BackgroundTasks** | — |
