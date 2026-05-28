"""
External Upload Route — accepts a ZIP file uploaded by the user as their edited version.

Endpoint:
  POST /jobs/{job_id}/upload (multipart/form-data)
    - zip_file: UploadFile — user's edited ZIP file

Flow:
  1. Validate it is a valid ZIP file
  2. Extract contents with zip_handler.extract_zip()
  3. Compute diff vs original model_zip (reuse save-to-model flow)
  4. Embed diff in Vector DB
  5. Store as user_zip in S3

Response:
  { "status": "uploaded", "improvement_summary": "..." }
"""

from fastapi import APIRouter

router = APIRouter()

# TODO: Implement POST /jobs/{job_id}/upload route
# TODO: Accept multipart form with zip_file field
# TODO: Validate ZIP, extract, diff, embed, store
