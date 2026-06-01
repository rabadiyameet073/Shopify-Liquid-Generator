# 🛍️ Shopify Liquid Generator v2.0

> AI-Powered Theme Code Generator — Upload a UI screenshot, chat with the agent, get production-ready Shopify Liquid, CSS, JS & Schema files.

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- API Keys: Gemini, OpenAI, Anthropic, Pinecone
- AWS S3 or Cloudflare R2 bucket

### 1. Clone & Configure

```bash
git clone https://github.com/your-username/shopify-liquid-generator.git
cd shopify-liquid-generator

# Copy environment template
cp .env.example .env
# → Fill in all API keys and database URL in .env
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
# Create PostgreSQL database
psql -c "CREATE DATABASE liquid_gen;"

# Run migrations
cd backend
alembic upgrade head
```

If you prefer pgAdmin4, create the same `liquid_gen` database there under your local PostgreSQL server, then set `DATABASE_URL` to match your username, password, host, and port.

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
┌─────────────────────┐         ┌──────────────────────┐
│ Left:   Agent Chat  │◄──WS──►│ AI Pipeline           │
│ Center: Code Editor │◄─REST─►│ ├ GPT-4o Vision       │
│ Right:  Preview     │         │ ├ Vector DB (RAG)     │
└─────────────────────┘         │ ├ Claude Code Gen     │
                                │ └ ZIP + DB Storage    │
                                └──────────────────────┘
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
| Image Analysis | OpenAI GPT-4o Vision |
| Code Generation | Anthropic Claude |
| Embeddings | OpenAI text-embedding-3-small |
| Vector Database | Pinecone / pgvector |
| File Storage | AWS S3 / Cloudflare R2 |
| Metadata DB | PostgreSQL |
| Migrations | Alembic |
