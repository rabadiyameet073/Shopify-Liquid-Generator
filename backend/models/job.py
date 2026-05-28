"""
SQLAlchemy model for the `jobs` table.
Tracks every generation job with its metadata, status, and cost totals.

Columns:
  - job_id: UUID primary key (auto-generated)
  - tags: ARRAY of TEXT — auto-generated tags like ["hero", "dark-theme"]
  - description: TEXT — auto-generated job description
  - user_prompt: TEXT — user's customization instructions
  - image_description: TEXT — GPT-4o Vision output markdown
  - section_image_provided: BOOLEAN — whether full-section image was uploaded
  - status: ENUM — pending / processing / done / failed
  - total_cost_usd: NUMERIC(12,6) — sum of all step costs
  - total_tokens: INTEGER — sum of all tokens used
  - system_prompt_version: VARCHAR — e.g. "v2_0"
  - created_at: TIMESTAMP — job creation time
  - updated_at: TIMESTAMP — last modified time
"""

from db import Base

# TODO: Import required SQLAlchemy column types (Column, String, Text, Boolean, etc.)
# TODO: Import UUID type from sqlalchemy.dialects.postgresql
# TODO: Define Job class inheriting from Base with __tablename__ = "jobs"
# TODO: Define all columns listed above
# TODO: Add to_dict() method for serialization
