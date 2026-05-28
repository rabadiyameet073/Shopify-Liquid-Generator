"""
Save to Model Route — POST /jobs/{job_id}/save-to-model
Processes user edits and stores them in the Vector Database (feedback loop).

Endpoint:
  POST /jobs/{job_id}/save-to-model
    Body: { "edited_files": { "filename": "content", ... } }

Flow:
  1. Fetch original model_zip bytes from S3
  2. Extract original files using zip_handler.extract_zip()
  3. Compute diff using diff_service.compute_diff(original, edited)
  4. Embed diff text using vector_service.embed_and_store()
  5. Package edited files into user_zip using zip_handler.create_zip()
  6. Upload user_zip to S3 (overwrite if exists)

Response:
  { "status": "saved", "improvement_summary": "..." }
"""

from fastapi import APIRouter

router = APIRouter()

# TODO: Implement POST /jobs/{job_id}/save-to-model route
# TODO: Fetch model_zip from S3 and extract original files
# TODO: Compute diff and embed in Vector DB
# TODO: Save user_zip to S3
# TODO: Return improvement summary
