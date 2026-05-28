"""
Generation Route — POST /generate
Orchestrates the full 5-step AI generation pipeline.

Endpoint:
  POST /generate (multipart/form-data)
    - component_image: UploadFile (required) — component screenshot
    - section_image: UploadFile (optional) — full-section screenshot
    - user_prompt: str (required) — customization instructions

Pipeline Steps:
  Step 0: Generate UUID job_id, create job row in DB (status=processing)
  Step 1: Call image_description.describe_image() → log cost
  Step 2: Call vector_service.fetch_context() → log cost
  Step 3: Call code_generation.generate_code() → log cost
  Step 4: Call zip_handler.create_zip() to package files
  Step 5: Upload images + model_zip to S3, update DB (status=done)

  Send WebSocket notifications after each step.

Response:
  { "job_id": "...", "files": { filename: content }, "total_cost_usd": 0.029 }

Error handling:
  If any step fails → set job status to "failed" → return structured error
"""

from fastapi import APIRouter, UploadFile, File, Form

router = APIRouter()

# TODO: Implement POST /generate route
# TODO: Accept multipart form with component_image, section_image, user_prompt
# TODO: Orchestrate all 5 pipeline steps in sequence
# TODO: Log cost after each AI API call
# TODO: Send WebSocket progress notifications
# TODO: Handle errors gracefully (set job status=failed)
