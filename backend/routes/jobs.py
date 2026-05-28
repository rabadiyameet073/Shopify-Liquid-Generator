"""
Jobs Routes — CRUD operations for job management.

Endpoints:
  GET    /jobs                       — List all jobs with status and cost
  GET    /jobs/{job_id}              — Get full job details
  GET    /jobs/{job_id}/files        — Get all file contents for editor
  GET    /jobs/{job_id}/download/model — Download original AI-generated ZIP
  GET    /jobs/{job_id}/download/user  — Download user-edited ZIP (404 if none)
  DELETE /jobs/{job_id}              — Delete job and all associated files
"""

from fastapi import APIRouter

router = APIRouter()

# TODO: Implement GET /jobs — query all jobs from DB, return list with cost badges
# TODO: Implement GET /jobs/{job_id} — return full job details
# TODO: Implement GET /jobs/{job_id}/files — load files from S3 ZIP
# TODO: Implement GET /jobs/{job_id}/download/model — stream model_zip from S3
# TODO: Implement GET /jobs/{job_id}/download/user — stream user_zip, 404 if missing
# TODO: Implement DELETE /jobs/{job_id} — delete S3 files + DB rows
