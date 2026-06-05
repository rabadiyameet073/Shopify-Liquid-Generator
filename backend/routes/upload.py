"""
External Upload Route — accepts a ZIP file uploaded by the user as their edited version.

Endpoint:
  POST /jobs/{job_id}/upload (multipart/form-data)
    - zip_file: UploadFile — user's edited ZIP file

Flow:
  1. Validate it is a valid ZIP file
  2. Extract contents with zip_handler.extract_zip()
  3. Compute diff vs original model output
  4. Embed diff in Vector DB (graceful fallback)
  5. Save user_zip.zip + user_output/ files locally
"""

import uuid
import zipfile
import io
import traceback
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from db import get_session
from config import settings
from models.job import Job, JobFile
from services import zip_handler, diff_service, storage_service, learning_service

router = APIRouter()


@router.post("/{job_id}/upload")
async def upload_user_zip(
    job_id: str,
    zip_file: UploadFile = File(...),
    db: Session = Depends(get_session)
):
    """Accept a user-edited ZIP file, compute diff, embed, and store locally."""

    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    try:
        file_bytes = await zip_file.read()

        # Validate ZIP
        try:
            test_buffer = io.BytesIO(file_bytes)
            with zipfile.ZipFile(test_buffer, "r") as zf:
                zf.testzip()
        except zipfile.BadZipFile:
            raise HTTPException(status_code=400, detail="Invalid ZIP file")

        # Extract user files
        edited_files = zip_handler.extract_zip(file_bytes)
        if not edited_files:
            raise HTTPException(status_code=400, detail="ZIP file is empty or contains no readable files")

        # Read original model files
        original_files = storage_service.read_model_output_files(job_id)
        if not original_files:
            try:
                model_zip_bytes = storage_service.read_model_zip(job_id)
                original_files = zip_handler.extract_zip(model_zip_bytes)
            except FileNotFoundError:
                pass

        # Compute diff
        diff_text, improvement_notes = diff_service.compute_diff(original_files, edited_files)

        diff_tokens = 0
        if diff_text:
            try:
                improvement_notes, diff_tokens = await learning_service.persist_improvement_learning(
                    db, job, diff_text, improvement_notes or ""
                )
            except Exception as e:
                print(f"[UPLOAD] Learning pipeline skipped: {e}")

        # Save locally: user_output/ files + user_zip.zip
        storage_service.save_user_output_files(job_id, edited_files)
        storage_service.save_user_zip(job_id, file_bytes)

        # Save uploaded files into the database (job_files table)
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

        print(f"[UPLOAD] User ZIP uploaded for job {job_id}: {improvement_notes}")

        return JSONResponse(content={
            "status": "uploaded",
            "improvement_summary": improvement_notes or "Upload complete, no diff computed.",
            "files_count": len(edited_files),
        })

    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
