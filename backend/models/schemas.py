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

# TODO: Define all request schemas listed above
# TODO: Define all response schemas listed above
# TODO: Each schema should have typed fields with defaults where appropriate
