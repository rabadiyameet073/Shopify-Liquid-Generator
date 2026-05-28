"""
Storage Service — S3/R2 file operations for images and ZIP archives.
Supports both AWS S3 and Cloudflare R2 (S3-compatible API).

Key patterns:
  - jobs/{job_id}/component_image.{ext}  — component screenshot
  - jobs/{job_id}/section_image.{ext}    — full-section screenshot
  - jobs/{job_id}/model_zip.zip          — AI-generated ZIP (IMMUTABLE)
  - jobs/{job_id}/user_zip.zip           — user-edited ZIP (overwritten on re-save)

Core functions:
  - upload_file(key, file_bytes, content_type) → str
  - download_file(key) → bytes
  - delete_file(key)
  - file_exists(key) → bool

Helper functions:
  - upload_component_image(job_id, ext, image_bytes)
  - upload_section_image(job_id, ext, image_bytes)
  - upload_model_zip(job_id, zip_bytes) — WRITE-ONCE, raises if exists
  - upload_user_zip(job_id, zip_bytes) — always overwrites
  - download_model_zip(job_id) → bytes
  - download_user_zip(job_id) → bytes
  - delete_job_files(job_id) — deletes all files for a job
"""

# TODO: Import boto3 and config settings
# TODO: Create S3 client factory with optional R2 endpoint_url
# TODO: Implement all core and helper functions listed above
# TODO: Enforce model_zip immutability in upload_model_zip()
