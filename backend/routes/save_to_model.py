"""
Save to Model Route — POST /jobs/{job_id}/save-to-model
Processes user edits and stores them in the Vector Database (feedback loop).

Endpoint:
  POST /jobs/{job_id}/save-to-model
    Body: { "edited_files": { "filename": "content", ... } }

Flow:
  1. Read original files from Storage/jobs/{job_id}/model_output/
  2. Compute diff using diff_service.compute_diff(original, edited)
  3. Embed diff text using vector_service.embed_and_store() (graceful fallback)
  4. Save edited files to user_output/ + create user_zip.zip
"""

import traceback
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from db import get_session
from models.job import Job, JobFile
from models.schemas import SaveToModelRequest
from services import zip_handler, diff_service, storage_service, learning_service

router = APIRouter()


@router.post("/{job_id}/save-to-model")
async def save_to_model(job_id: str, request: SaveToModelRequest, db: Session = Depends(get_session)):
    """Process user edits: compute diff, embed in Vector DB, save locally."""

    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    try:
        edited_files = request.edited_files

        # Step 1: Read original files from model_output/
        original_files = storage_service.read_model_output_files(job_id)

        if not original_files:
            # Fallback: extract from model_zip.zip
            try:
                zip_bytes = storage_service.read_model_zip(job_id)
                original_files = zip_handler.extract_zip(zip_bytes)
            except FileNotFoundError:
                pass

        if not original_files:
            raise HTTPException(status_code=404, detail="Original model files not found")

        # Step 2: Compute diff
        diff_text, improvement_notes = diff_service.compute_diff(original_files, edited_files)

        if not diff_text:
            return JSONResponse(content={
                "status": "no_changes",
                "improvement_summary": "No changes detected between original and edited files."
            })

        # Step 3: LLM summary + chunking + vector store (V3 learning pipeline)
        diff_tokens = 0
        try:
            improvement_notes, diff_tokens = await learning_service.persist_improvement_learning(
                db, job, diff_text, improvement_notes
            )
            print(f"[SAVE] Learning stored for job {job_id} ({diff_tokens} embed tokens)")
        except Exception as e:
            print(f"[SAVE] Learning pipeline skipped: {e}")

        # Step 4: Save edited files locally + create user_zip.zip
        storage_service.save_user_output_files(job_id, edited_files)

        user_zip_bytes = zip_handler.create_zip(edited_files)
        storage_service.save_user_zip(job_id, user_zip_bytes)

        # Save generated file versions to job_files SQL table
        for filepath, content in edited_files.items():
            # Get latest version from db
            latest = db.query(JobFile).filter(
                JobFile.job_id == job_id,
                JobFile.file_name == filepath
            ).order_by(JobFile.version.desc()).first()
            
            new_version = (latest.version + 1) if latest else 1
            ext = filepath.split('.')[-1]
            
            job_file = JobFile(
                job_id=job_id,
                file_name=filepath,
                file_type=ext,
                content=content,
                version=new_version
            )
            db.add(job_file)

        db.commit()

        print(f"[SAVE] User edits saved for job {job_id}: {improvement_notes}")

        return JSONResponse(content={
            "status": "saved",
            "improvement_summary": improvement_notes,
            "diff_tokens": diff_tokens,
        })

    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to save edits: {str(e)}")
