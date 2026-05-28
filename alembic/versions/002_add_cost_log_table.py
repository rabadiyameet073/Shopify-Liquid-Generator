"""
Migration 002 — Create cost_logs table.

Columns:
  - log_id: UUID primary key
  - job_id: UUID foreign key → jobs.job_id (CASCADE)
  - step: ENUM (image_desc, vector_fetch, code_gen, diff_embed)
  - model: VARCHAR(100)
  - input_tokens: INTEGER
  - output_tokens: INTEGER
  - cost_usd: NUMERIC(12,6)
  - recorded_at: TIMESTAMP WITH TIME ZONE

Run with: alembic upgrade head
"""

# TODO: Implement Alembic migration using op.create_table()
# TODO: Create pipeline_step enum type
# TODO: Add foreign key constraint to jobs.job_id
