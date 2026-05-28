"""
Cost Routes — cost reporting endpoints.

Endpoints:
  GET /cost/summary         — All-time totals broken down by AI provider
  GET /cost/jobs             — Per-job cost list
  GET /jobs/{job_id}/cost    — Step-by-step cost breakdown for one job
"""

from fastapi import APIRouter

router = APIRouter()

# TODO: Implement GET /cost/summary — aggregate cost_logs by model
# TODO: Implement GET /cost/jobs — join jobs + cost_logs, return per-job totals
# TODO: Implement GET /jobs/{job_id}/cost — return all cost_logs rows for a job
