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

import uuid as _uuid
from sqlalchemy import Column, String, Text, Integer, Numeric, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from db import Base

# Match the PostgreSQL ENUM type for pipeline steps
StepType = Enum(
    'image_desc', 'vector_fetch', 'code_gen', 'diff_embed',
    name='step_type', create_type=False
)


class CostLog(Base):
    __tablename__ = "cost_logs"

    log_id = Column(String, primary_key=True, default=lambda: str(_uuid.uuid4()))
    job_id = Column(String, ForeignKey("jobs.job_id", ondelete="CASCADE"), nullable=False)
    step = Column(String, nullable=False)  # image_desc / vector_fetch / code_gen / diff_embed
    model = Column(String, nullable=False)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    cost_usd = Column(Numeric(12, 6), default=0.0)
    recorded_at = Column(DateTime, server_default=func.now())

    def to_dict(self):
        return {
            "log_id": self.log_id,
            "job_id": self.job_id,
            "step": self.step,
            "model": self.model,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cost_usd": float(self.cost_usd) if self.cost_usd else 0.0,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None
        }
