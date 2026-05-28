"""
Migration 001 — Create jobs table.

Columns:
  - job_id: UUID primary key
  - tags: TEXT[]
  - description: TEXT
  - user_prompt: TEXT
  - image_description: TEXT
  - section_image_provided: BOOLEAN
  - status: ENUM (pending, processing, done, failed)
  - total_cost_usd: NUMERIC(12,6)
  - total_tokens: INTEGER
  - system_prompt_version: VARCHAR(20)
  - created_at: TIMESTAMP WITH TIME ZONE
  - updated_at: TIMESTAMP WITH TIME ZONE

Run with: alembic upgrade head
"""

# TODO: Implement Alembic migration using op.create_table()
# TODO: Create job_status enum type
# TODO: Add all columns listed above
