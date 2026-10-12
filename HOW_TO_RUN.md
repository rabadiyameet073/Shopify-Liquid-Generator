# 🚀 How to Run — Shopify Liquid Generator v3.0

A full-stack AI-powered Shopify theme code generator.
- **Backend**: FastAPI (Python) on port `8000`
- **Frontend**: React + Vite on port `5173`
- **Database**: PostgreSQL with `pgvector` extension

---

## 📋 Prerequisites

Make sure the following are installed on your machine:

| Tool | Version | Why |
|---|---|---|
| Python | 3.10+ | Backend runtime |
| Node.js | 18+ | Frontend runtime |
| PostgreSQL | 14+ | Database (with pgvector extension) |
| Git | any | Clone/version control |

---

## 🗂️ Project Structure

```
shopify/
├── backend/          ← FastAPI app (main.py, routes/, services/, models/)
├── frontend/         ← React + Vite app (src/)
├── alembic/          ← DB migration files
├── scratch/          ← One-off test scripts (not production)
├── .env              ← Your local environment variables (DO NOT commit)
├── .env.example      ← Template for .env
├── requirements.txt  ← Python dependencies
└── HOW_TO_RUN.md     ← This file
```

---

## ⚙️ Step 1 — Environment Variables

Copy the example env file and fill in your API keys:

```powershell
# In the project root (d:\shopify)
copy .env.example .env
```

Then open `.env` and fill in the required values:

```env
# ── Required AI API Keys ───────────────────────────────────────────────────
HUGGINGFACE_API_KEY=hf_your-token-here      # Free — image description, embeddings, IDE chat
OPENAI_API_KEY=sk-your-openai-key           # Paid — code generation

# Optional (alternate providers)
# GEMINI_API_KEY=your-gemini-api-key
# ANTHROPIC_API_KEY=sk-ant-...

# ── Database ───────────────────────────────────────────────────────────────
DATABASE_URL=postgresql://postgres:password@localhost:5432/liquid_gen

# ── App ────────────────────────────────────────────────────────────────────
SECRET_KEY=your-secret-key-change-me
CORS_ORIGINS=http://localhost:5173

# ── Frontend (Vite) ────────────────────────────────────────────────────────
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_BASE_URL=ws://localhost:8000
```

> **Tip**: You need at least ONE AI provider key configured. HuggingFace is free for image description and embeddings. OpenAI (or Gemini/Anthropic) is needed for code generation.

---

## 🐘 Step 2 — Set Up PostgreSQL Database

1. **Install PostgreSQL** (if not already): https://www.postgresql.org/download/

2. **Install pgvector extension** (required for vector search):
   ```sql
   -- Run in psql as superuser
   CREATE EXTENSION IF NOT EXISTS vector;
   ```

3. **Create the database**:
   ```sql
   CREATE DATABASE liquid_gen;
   ```

4. **Update `DATABASE_URL`** in `.env` with your credentials:
   ```
   DATABASE_URL=postgresql://your_user:your_password@localhost:5432/liquid_gen
   ```

> The backend will **auto-create all tables** on first startup — no manual schema needed.

---

## 🐍 Step 3 — Set Up Python Backend

### 3.1 — Create & Activate Virtual Environment

```powershell
# In the project root (d:\shopify)
python -m venv .venv

# Activate (Windows PowerShell)
.venv\Scripts\activate
```

### 3.2 — Install Python Dependencies

```powershell
pip install -r requirements.txt
```

### 3.3 — Run the Backend Server

```powershell
# Make sure .venv is activated, then:
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

✅ Backend is live at: **http://localhost:8000**
📖 API docs (Swagger UI): **http://localhost:8000/docs**
❤️ Health check: **http://localhost:8000/health**

---

## ⚛️ Step 4 — Set Up React Frontend

### 4.1 — Install Node Dependencies

```powershell
cd frontend
npm install
```

### 4.2 — Run the Frontend Dev Server

```powershell
npm run dev
```

✅ Frontend is live at: **http://localhost:5173**

> If port `5173` is already in use, Vite will automatically pick the next available port (e.g., `5174`). Update `CORS_ORIGINS` in `.env` if this happens.

---

## 🏃 Quick Start (TL;DR — Both Servers Together)

Open **two separate terminals** and run:

**Terminal 1 — Backend:**
```powershell
cd d:\shopify
.venv\Scripts\activate
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 — Frontend:**
```powershell
cd d:\shopify\frontend
npm run dev
```

Then open **http://localhost:5173** in your browser.

---

## 🤖 AI Provider Configuration

The app supports multiple AI providers. Configure them via `.env`:

| Role | Provider Options | Key Env Vars |
|---|---|---|
| Image Description | `huggingface` (free), `google`, `openai` | `IMAGE_DESC_PROVIDER`, `IMAGE_DESC_MODEL` |
| Code Generation | `openai`, `google`, `anthropic` | `CODE_GEN_PROVIDER`, `CODE_GEN_MODEL` |
| Embeddings | `huggingface` (free), `google` | `EMBEDDING_PROVIDER`, `EMBEDDING_MODEL` |
| IDE Chat (text) | `huggingface` (free), `openai` | `EDITOR_CHAT_PROVIDER`, `EDITOR_CHAT_MODEL` |
| IDE Chat (code) | `openai`, `google`, `anthropic` | `EDITOR_CODE_PROVIDER`, `EDITOR_CODE_MODEL` |

**Default / Recommended Setup (mix of free + paid):**
```env
IMAGE_DESC_PROVIDER=huggingface
IMAGE_DESC_MODEL=Salesforce/blip2-opt-2.7b

CODE_GEN_PROVIDER=openai
CODE_GEN_MODEL=gpt-4o

EMBEDDING_PROVIDER=huggingface
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

EDITOR_CHAT_PROVIDER=huggingface
EDITOR_CHAT_MODEL=HuggingFaceH4/zephyr-7b-beta

EDITOR_CODE_PROVIDER=openai
EDITOR_CODE_MODEL=gpt-4o
```

---

## 🧪 Running Tests

```powershell
# Activate .venv first
cd d:\shopify
.venv\Scripts\activate

# Run all tests
pytest backend/tests/ -v

# Run a specific test file
pytest backend/tests/test_huggingface_chat.py -v
pytest backend/tests/test_hf_and_conv.py -v
```

---

## 🛠️ API Endpoints Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/generate` | Start a new Liquid code generation job |
| `GET` | `/jobs` | List all jobs |
| `GET` | `/jobs/{id}` | Get a specific job |
| `DELETE` | `/jobs/{id}` | Delete a job |
| `POST` | `/jobs/{id}/save-to-model` | Save job output for vector learning |
| `POST` | `/jobs/{id}/upload` | Upload files to a job |
| `GET` | `/cost/summary` | Cost tracking summary |
| `GET` | `/cost/jobs` | Per-job cost breakdown |
| `WS` | `/ws/jobs/{id}/progress` | WebSocket for real-time progress |

Full interactive docs: **http://localhost:8000/docs**

---

## ❗ Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Make sure `.venv` is activated and `pip install -r requirements.txt` was run |
| `Database connection error` | Check `DATABASE_URL` in `.env`, make sure PostgreSQL is running |
| `pgvector not found` | Run `CREATE EXTENSION IF NOT EXISTS vector;` in your PostgreSQL database |
| Frontend shows `Network Error` | Make sure backend is running on port `8000`; check `VITE_API_BASE_URL` in `frontend/.env` |
| Port `5173` in use | Vite auto-picks next port; update `CORS_ORIGINS` in root `.env` to match |
| `API key not configured` | Check backend startup logs — it prints `[CONFIG WARNING]` for missing keys |

---

## 📦 Production Build (Optional)

```powershell
# Build frontend static files
cd frontend
npm run build
# Output goes to frontend/dist/
```

For production, serve the FastAPI app behind a reverse proxy (e.g., Nginx) and serve `frontend/dist/` as static files.
