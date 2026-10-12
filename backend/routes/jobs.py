"""
Jobs Routes — CRUD operations for job management.

Endpoints:
  GET    /jobs                       — List all jobs with status and cost
  GET    /jobs/{job_id}              — Get full job details
  GET    /jobs/{job_id}/files        — Get all file contents for editor
  GET    /jobs/{job_id}/download/model — Download original AI-generated ZIP
  GET    /jobs/{job_id}/download/user  — Download user-edited ZIP (404 if none)
  DELETE /jobs/{job_id}              — Delete job and all associated files

All files read from local Storage/jobs/{job_id}/ folder.
"""

import traceback
import io
import uuid
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from config import settings
from db import get_session
from models.job import Job, JobFile, JobTag, ImprovementChunk, EditorChatHistory
from models.cost_log import CostLog
from services import storage_service, zip_handler
from services.cost_calculator import calculate_cost
router = APIRouter()


@router.get("")
async def list_jobs(db: Session = Depends(get_session)):
    """List all jobs with status and cost badges."""
    try:
        jobs = db.query(Job).order_by(desc(Job.created_at)).all()
        return JSONResponse(content={
            "jobs": [job.to_dict() for job in jobs]
        })
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{job_id}")
async def get_job(job_id: str, db: Session = Depends(get_session)):
    """Get full job details."""
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    return JSONResponse(content=job.to_dict())


@router.get("/{job_id}/files")
async def get_job_files(job_id: str, db: Session = Depends(get_session)):
    """Get all file contents for the code editor."""
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    files = storage_service.read_job_files_for_editor(job_id)

    if not files:
        raise HTTPException(status_code=404, detail=f"No files found for job: {job_id}")

    return JSONResponse(content={"files": files})


@router.get("/{job_id}/cost")
async def get_job_cost(job_id: str, db: Session = Depends(get_session)):
    """Step-by-step cost breakdown for one job (matches frontend API client)."""
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    cost_logs = (
        db.query(CostLog)
        .filter(CostLog.job_id == job_id)
        .order_by(CostLog.recorded_at)
        .all()
    )
    steps = [cl.to_dict() for cl in cost_logs]
    total_cost = sum(float(cl.cost_usd or 0) for cl in cost_logs)
    total_tokens = sum((cl.input_tokens or 0) + (cl.output_tokens or 0) for cl in cost_logs)

    return JSONResponse(content={
        "job_id": job_id,
        "total_cost_usd": round(total_cost, 6),
        "total_tokens": total_tokens,
        "steps": steps,
    })


@router.get("/{job_id}/download/model")
async def download_model_zip(job_id: str, db: Session = Depends(get_session)):
    """Download the original AI-generated ZIP."""
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    try:
        zip_bytes = storage_service.read_model_zip(job_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Model ZIP not found for job: {job_id}")

    return StreamingResponse(
        io.BytesIO(zip_bytes),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{job_id}-model.zip"'}
    )


@router.get("/{job_id}/download/user")
async def download_user_zip(job_id: str, db: Session = Depends(get_session)):
    """Download the user-edited ZIP (404 if none exists)."""
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    try:
        zip_bytes = storage_service.read_user_zip(job_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"No user edits found for job: {job_id}")

    return StreamingResponse(
        io.BytesIO(zip_bytes),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{job_id}-user.zip"'}
    )


@router.delete("/{job_id}")
async def delete_job(job_id: str, db: Session = Depends(get_session)):
    """Delete a job and all associated files."""
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    try:
        # Delete cost logs and all workspace children tables first
        db.query(CostLog).filter(CostLog.job_id == job_id).delete()
        db.query(JobFile).filter(JobFile.job_id == job_id).delete()
        db.query(JobTag).filter(JobTag.job_id == job_id).delete()
        db.query(ImprovementChunk).filter(ImprovementChunk.job_id == job_id).delete()
        db.query(EditorChatHistory).filter(EditorChatHistory.job_id == job_id).delete()

        # Delete the job record
        db.delete(job)
        db.commit()

        # Delete entire job folder from Storage/jobs/{job_id}/
        storage_service.delete_job(job_id)

        print(f"[DELETE] Job {job_id} deleted successfully")
        return JSONResponse(content={"deleted": True, "job_id": job_id})

    except Exception as e:
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete job: {str(e)}")


from pydantic import BaseModel
from typing import Dict, Optional
from models.job import EditorChatHistory
from services import editor_chat_service

class ChatRequest(BaseModel):
    instruction: str
    files: Dict[str, str]
    active_file: Optional[str] = None


@router.post("/{job_id}/chat")
async def chat_with_assistant(
    job_id: str,
    chat_req: ChatRequest,
    db: Session = Depends(get_session)
):
    """Chat assistant modifies workspace code based on user prompt instructions."""
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    try:
        # 1. Log the user instruction message
        user_message = EditorChatHistory(
            job_id=job_id,
            message=chat_req.instruction,
            role="user"
        )
        db.add(user_message)
        db.flush()

        # 2. Invoke LangChain code modification agent
        updated_files, assistant_message, chat_in, chat_out = await editor_chat_service.modify_code_with_chat(
            files=chat_req.files,
            active_file=chat_req.active_file,
            instruction=chat_req.instruction,
        )

        if settings.ENABLE_COST_TRACKING and (chat_in or chat_out):
            editor_code_model = settings.EDITOR_CODE_MODEL or settings.CODE_GEN_MODEL
            cost_usd = calculate_cost(editor_code_model, chat_in, chat_out)
            db.add(
                CostLog(
                    log_id=str(uuid.uuid4()),
                    job_id=job_id,
                    step="editor_chat",
                    model=f"{settings.EDITOR_CHAT_MODEL}+{editor_code_model}",
                    input_tokens=chat_in,
                    output_tokens=chat_out,
                    cost_usd=cost_usd,
                )
            )
            job.total_cost_usd = float(job.total_cost_usd or 0) + cost_usd
            job.total_tokens = (job.total_tokens or 0) + chat_in + chat_out

        # 3. Log the assistant response message
        agent_message = EditorChatHistory(
            job_id=job_id,
            message=assistant_message,
            role="agent"
        )
        db.add(agent_message)
        db.commit()

        return JSONResponse(content={
            "files": updated_files,
            "message": assistant_message
        })

    except Exception as e:
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Assistant chat failed: {str(e)}")


@router.get("/{job_id}/chat")
async def get_chat_history(
    job_id: str,
    db: Session = Depends(get_session)
):
    """Retrieve chat logs for a specific job workspace session."""
    history = db.query(EditorChatHistory).filter(EditorChatHistory.job_id == job_id).order_by(EditorChatHistory.created_at).all()
    return JSONResponse(content={
        "history": [msg.to_dict() for msg in history]
    })
