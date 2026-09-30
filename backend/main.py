"""
FastAPI application entry point.
Configures CORS, registers all routes, and exposes the health endpoint.

Routes registered:
  - generate.router   → POST /generate
  - jobs.router       → GET /jobs, GET /jobs/{id}, DELETE /jobs/{id}
  - save_to_model.router → POST /jobs/{id}/save-to-model
  - upload.router     → POST /jobs/{id}/upload
  - cost.router       → GET /cost/summary, GET /cost/jobs
  - jobs.router       → GET /jobs/{id}/cost (per-job breakdown)
  - ws.router         → WS /ws/jobs/{id}/progress
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from db import Base, engine
from models.job import Job, JobFile, JobTag, ImprovementChunk, EditorChatHistory
from models.cost_log import CostLog

from routes import generate, jobs, save_to_model, upload, cost, ws


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle for the FastAPI application."""
    # ── Startup ──
    print("\n[STARTUP] Shopify Liquid Generator v3.0 — Starting up...")
    print(f"   Image Description: {settings.IMAGE_DESC_PROVIDER} / {settings.IMAGE_DESC_MODEL}")
    print(f"   Code Generation:   {settings.CODE_GEN_PROVIDER} / {settings.CODE_GEN_MODEL}")
    print(f"   Embedding:         {settings.EMBEDDING_PROVIDER} / {settings.EMBEDDING_MODEL}")
    print(f"   IDE chat (text):   {settings.EDITOR_CHAT_PROVIDER} / {settings.EDITOR_CHAT_MODEL}")
    editor_code_model = settings.EDITOR_CODE_MODEL or settings.CODE_GEN_MODEL
    print(f"   IDE chat (code):   {settings.EDITOR_CODE_PROVIDER} / {editor_code_model}")
    print(f"   System Prompt:     {settings.SYSTEM_PROMPT_VERSION}")
    print(f"   Cost Tracking:     {'ON' if settings.ENABLE_COST_TRACKING else 'OFF'}")
    settings.validate_or_warn()

    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            try:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
                conn.commit()
            except Exception:
                conn.rollback()
        Base.metadata.create_all(bind=engine)
        print("   [DB] Database tables verified/created successfully.")
    except Exception as db_err:
        print(f"   [DB WARNING] Database table creation failed: {db_err}")
        print("   [DB WARNING] App will run but DB-dependent features may fail.")

    print("   Ready to accept requests.\n")

    yield  # App is running

    # ── Shutdown ──
    print("\n[SHUTDOWN] Shopify Liquid Generator v3.0 — Shutting down...")


app = FastAPI(
    title="Shopify Liquid Generator",
    description="AI-powered Shopify theme code generator — v3.0 (Gemini + LangChain + FastAPI)",
    version="3.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register all routes ───────────────────────────────────────────────────
app.include_router(generate.router, prefix="/generate", tags=["generate"])
app.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
app.include_router(save_to_model.router, prefix="/jobs", tags=["save-to-model"])
app.include_router(upload.router, prefix="/jobs", tags=["upload"])
app.include_router(cost.router, prefix="/cost", tags=["cost"])
app.include_router(ws.router, prefix="/ws", tags=["websocket"])


@app.get("/health")
async def health_check():
    """Health check endpoint — returns { "status": "ok" }."""
    return {"status": "ok"}
