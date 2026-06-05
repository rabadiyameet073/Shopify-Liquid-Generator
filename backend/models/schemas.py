"""
Pydantic request/response schemas for API validation.

Schemas defined here:
  Request:
    - GenerateRequest: user_prompt (str)
    - SaveToModelRequest: edited_files (dict[str, str])

  Response:
    - JobResponse: full job details
    - JobListItem: compact job for list views
    - GenerateResponse: job_id, files, cost
    - SaveToModelResponse: status, improvement_summary
    - CostLogResponse: single cost log entry
    - CostBreakdown: per-job cost with step details
    - CostSummary: all-time totals by provider
    - UploadResponse: external ZIP upload result
    - HealthResponse: health check
    - ErrorResponse: standard error format
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ── Request Schemas ──────────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    """Request body for POST /generate (used only when sending JSON, not multipart)."""
    user_prompt: str = ""


class SaveToModelRequest(BaseModel):
    """Request body for POST /jobs/{job_id}/save-to-model."""
    edited_files: dict[str, str]


# ── Response Schemas ─────────────────────────────────────────────────────

class JobResponse(BaseModel):
    """Full job details."""
    job_id: str
    tags: Optional[list[str]] = None
    description: Optional[str] = None
    user_prompt: Optional[str] = None
    image_description: Optional[str] = None
    section_image_provided: bool = False
    status: str = "pending"
    total_cost_usd: float = 0.0
    total_tokens: int = 0
    system_prompt_version: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class JobListItem(BaseModel):
    """Compact job for list views."""
    job_id: str
    tags: Optional[list[str]] = None
    description: Optional[str] = None
    user_prompt: Optional[str] = None
    status: str = "pending"
    total_cost_usd: float = 0.0
    created_at: Optional[str] = None


class GenerateResponse(BaseModel):
    """Response from POST /generate."""
    job_id: str
    folder_name: str
    status: str
    message: str = ""
    files: Optional[dict[str, str]] = None
    total_cost_usd: float = 0.0
    total_tokens: int = 0
    saved_files: Optional[list[str]] = None


class SaveToModelResponse(BaseModel):
    """Response from POST /jobs/{job_id}/save-to-model."""
    status: str = "saved"
    improvement_summary: str = ""
    diff_tokens: int = 0


class UploadResponse(BaseModel):
    """Response from POST /jobs/{job_id}/upload."""
    status: str = "uploaded"
    improvement_summary: str = ""


class CostLogResponse(BaseModel):
    """Single cost log entry."""
    log_id: str
    job_id: str
    step: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    recorded_at: Optional[str] = None


class CostBreakdown(BaseModel):
    """Per-job cost with step details."""
    job_id: str
    total_cost_usd: float = 0.0
    total_tokens: int = 0
    steps: list[CostLogResponse] = []


class CostSummary(BaseModel):
    """All-time totals by provider/model."""
    total_cost_usd: float = 0.0
    total_tokens: int = 0
    total_jobs: int = 0
    by_model: dict[str, dict] = {}


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"


class ErrorResponse(BaseModel):
    """Standard error format."""
    error: str
    detail: Optional[str] = None
