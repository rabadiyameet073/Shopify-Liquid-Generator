"""
FastAPI application entry point.
Configures CORS, registers all routes, and exposes the health endpoint.

Routes registered:
  - generate.router   → POST /generate
  - jobs.router       → GET /jobs, GET /jobs/{id}, DELETE /jobs/{id}
  - save_to_model.router → POST /jobs/{id}/save-to-model
  - upload.router     → POST /jobs/{id}/upload
  - cost.router       → GET /cost/summary, GET /cost/jobs, GET /jobs/{id}/cost
  - ws.router         → WS /ws/jobs/{id}/progress
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings

from routes import generate

# TODO: Create FastAPI app instance with title, description, version
# TODO: Add CORS middleware using settings.CORS_ORIGINS
# TODO: Register all route modules with app.include_router()


app = FastAPI(
    title="Shopify Liquid Generator",
    description="AI-powered Shopify theme code generator — v2.0",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(generate.router, prefix="/generate", tags=["generate"])


@app.get("/health")
async def health_check():
    """Health check endpoint — returns { "status": "ok" }."""
    return {"status": "ok"}


# TODO: Add startup event to validate config and print startup message
