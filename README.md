# Shopify Liquid Generator v3.0

> AI-Powered Theme Code Generator — Upload a UI screenshot, get production-ready Shopify Liquid via **FastAPI + LangChain + Gemini**. Files live under `Storage/jobs/{job_id}/`.

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ with [pgvector](https://github.com/pgvector/pgvector) (optional for RAG; generation works without it)
- **GEMINI_API_KEY** (required)

### 1. Clone & Configure

```bash
git clone https://github.com/your-username/shopify-liquid-generator.git
cd shopify-liquid-generator

# Copy environment template
cp .env.example .env
# Set GEMINI_API_KEY and DATABASE_URL in .env (see .env.example)
```

### 2. Backend Setup

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# See backend/scripts/init_pgvector.sql
psql -U postgres -f backend/scripts/init_pgvector.sql
```

Set `DATABASE_URL` in `.env`. On first API start, tables are created via SQLAlchemy `create_all` and `CREATE EXTENSION vector` is attempted automatically.

### 4. Start Backend

```bash
cd backend
uvicorn main:app --reload --port 8000
# → API running at http://localhost:8000
# → Health check: GET http://localhost:8000/health
```

### 5. Frontend Setup

```bash
cd frontend
npm install
npm run dev
# → Opens at http://localhost:5173
```

## 📐 Architecture

```
Browser (IDE)                    FastAPI Backend
┌─────────────────────┐         ┌──────────────────────────┐
│ Left:   Agent Chat  │◄──WS──►│ LangChain AI Pipeline     │
│ Center: Code Editor │◄─REST─►│ ├ Gemini Vision (image)   │
│ Right:  Preview     │         │ ├ PGVector RAG            │
└─────────────────────┘         │ ├ Gemini Pro (code/chat)  │
                                │ └ Local Storage + Postgres│
                                └──────────────────────────┘
```

## 🗂️ Project Structure

```
├── backend/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Environment config
│   ├── db.py                # Database setup
│   ├── routes/              # API endpoints
│   ├── services/            # Business logic
│   ├── models/              # SQLAlchemy + Pydantic
│   └── prompts/             # AI system prompts
├── frontend/
│   └── src/
│       ├── components/      # React UI components
│       ├── hooks/           # Custom React hooks
│       ├── lib/             # API client & utils
│       └── types/           # TypeScript definitions
├── alembic/                 # Database migrations
├── .env.example             # Environment template
└── requirements.txt         # Python dependencies
```

## 🔑 Environment Variables

See [.env.example](.env.example) for the full list of required variables.

## 📚 Documentation

- [Features & Capabilities](about%20this%20project/new/01_FEATURES_AND_CAPABILITIES.md)
- [Task List](about%20this%20project/new/02_TASK_LIST.md)
- [Full README](about%20this%20project/new/README_v2.md)

## ⚙️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React + TypeScript + Tailwind CSS |
| Code Editor | Monaco Editor |
| Liquid Renderer | LiquidJS |
| Backend | Python FastAPI |
| Real-time | WebSockets |
| AI (all steps) | Google Gemini via LangChain |
| Embeddings | Gemini `text-embedding-004` |
| Vector Database | PostgreSQL + pgvector |
| File Storage | Local `Storage/jobs/{job_id}/` |
| Metadata DB | PostgreSQL |
| Migrations | Alembic |
