"""
SQLAlchemy model for the `cost_logs` table.
Tracks per-step cost for every AI API call in the pipeline.

Columns:
  - log_id: UUID primary key
  - job_id: UUID foreign key → jobs.job_id (CASCADE delete)
  - step: ENUM — image_desc / vector_fetch / code_gen / diff_embed
  - model: VARCHAR — e.g. "gpt-4o", "claude-sonnet-4-20250514"
  - input_tokens: INTEGER
  - output_tokens: INTEGER (default 0)
  - cost_usd: NUMERIC(12,6)
  - recorded_at: TIMESTAMP — step completion time
"""

from db import Base

# TODO: Import required SQLAlchemy column types
# TODO: Import UUID and ForeignKey
# TODO: Define CostLog class inheriting from Base with __tablename__ = "cost_logs"
# TODO: Define all columns listed above
# TODO: Add to_dict() method for serialization
