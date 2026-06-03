"""
SQLAlchemy model for the `jobs` table.
Tracks every generation job with its metadata, status, and cost totals.

Columns:
  - job_id: UUID primary key (auto-generated)
  - tags: ARRAY of TEXT — auto-generated tags like ["hero", "dark-theme"]
  - description: TEXT — auto-generated job description (readable folder name)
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

import uuid as _uuid
from sqlalchemy import Column, String, Text, Boolean, Numeric, Integer, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.sql import func
from db import Base

# Match the PostgreSQL ENUM type created in the database
JobStatus = Enum('pending', 'processing', 'done', 'failed', name='job_status', create_type=False)


class Job(Base):
    __tablename__ = "jobs"

    job_id = Column(String, primary_key=True)
    tags = Column(ARRAY(Text), nullable=True)
    description = Column(Text, nullable=True)
    user_prompt = Column(Text, nullable=True)
    image_description = Column(Text, nullable=True)
    section_image_provided = Column(Boolean, default=False)
    status = Column(JobStatus, default="pending")
    total_cost_usd = Column(Numeric(12, 6), default=0.0)
    total_tokens = Column(Integer, default=0)
    system_prompt_version = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    def to_dict(self):
        return {
            "job_id": str(self.job_id),
            "tags": self.tags,
            "description": self.description,
            "user_prompt": self.user_prompt,
            "status": self.status,
            "total_cost_usd": float(self.total_cost_usd) if self.total_cost_usd else 0.0,  # type: ignore
            "created_at": self.created_at.isoformat() if self.created_at else None  # type: ignore
        }
