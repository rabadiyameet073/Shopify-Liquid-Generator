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
from sqlalchemy import Column, String, Text, Boolean, Numeric, Integer, DateTime, Enum, ForeignKey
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
        from services import storage_service
        has_user_edits = False
        try:
            has_user_edits = storage_service.file_exists(self.job_id, "user_zip.zip")
        except Exception:
            pass
        error_message = None
        if self.status == "failed" and self.description:
            error_message = self.description

        return {
            "job_id": str(self.job_id),
            "tags": self.tags,
            "description": self.description,
            "user_prompt": self.user_prompt,
            "status": self.status,
            "error_message": error_message,
            "total_cost_usd": float(self.total_cost_usd) if self.total_cost_usd else 0.0,  # type: ignore
            "has_user_edits": has_user_edits,
            "created_at": self.created_at.isoformat() if self.created_at else None  # type: ignore
        }


class JobFile(Base):
    __tablename__ = "job_files"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.job_id", ondelete="CASCADE"), nullable=False)
    file_name = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # liquid, css, js, json, md, etc.
    content = Column(Text, nullable=False)
    version = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "file_name": self.file_name,
            "file_type": self.file_type,
            "content": self.content,
            "version": self.version,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class JobTag(Base):
    __tablename__ = "job_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.job_id", ondelete="CASCADE"), nullable=False)
    tag = Column(String, nullable=False)
    score = Column(Numeric(6, 4), default=1.0)

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "tag": self.tag,
            "score": float(self.score) if self.score else 1.0
        }


class ImprovementChunk(Base):
    __tablename__ = "improvement_chunks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.job_id", ondelete="CASCADE"), nullable=False)
    chunk_text = Column(Text, nullable=False)
    embedding = Column(ARRAY(Numeric), nullable=True)
    tag = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "chunk_text": self.chunk_text,
            "tag": self.tag,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class EditorChatHistory(Base):
    __tablename__ = "editor_chat_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.job_id", ondelete="CASCADE"), nullable=False)
    message = Column(Text, nullable=False)
    role = Column(String, nullable=False)  # "user" or "agent"
    created_at = Column(DateTime, server_default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "message": self.message,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
