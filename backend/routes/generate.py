"""
Generation Route — POST /generate
Orchestrates the full 5-step AI generation pipeline.

Endpoint:
  POST /generate (multipart/form-data)
    - images: List[UploadFile] (required)
    - user_prompt: str (required) — customization instructions

Pipeline Steps:
  Step 0: Generate UUID job_id, create job row in DB (status=pending)
  Step 1-5: To be implemented

Response:
  { "job_id": "...", "folder_name": "...", "status": "pending" }

Error handling:
  If any step fails → set job status to "failed" → return structured error
"""

import os
import re
import time
import uuid
import shutil
import zipfile
import traceback
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from db import get_session
from models.job import Job

router = APIRouter()

STORAGE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Storage"))
JOBS_DIR = os.path.join(STORAGE_DIR, "jobs")

@router.post("")
async def generate_code(
    images: List[UploadFile] = File(...),
    user_prompt: str = Form(""),
    db: Session = Depends(get_session)
):
    try:
        # Step 0: Generate a readable folder name from date+time + prompt tags
        date_str = time.strftime("%y%m%d-%H%M%S")
        clean_prompt = re.sub(r'[^a-zA-Z0-9\s]', '', user_prompt).strip()
        words = clean_prompt.split()
        slug = "-".join(words[:3]).lower() if words else "job"
        
        # We need a short random hash so jobs from the same second/prompt don't collide
        short_hash = uuid.uuid4().hex[:4]
        folder_name = f"{date_str}-{slug}-{short_hash}"
        
        # Use this readable string as the actual job_id
        job_id = folder_name
        
        # Define job directories using the readable folder name
        job_dir = os.path.join(JOBS_DIR, job_id)
        input_dir = os.path.join(job_dir, "input")
        extracted_dir = os.path.join(job_dir, "extracted")
        model_output_dir = os.path.join(job_dir, "model_output")
        diff_workspace_dir = os.path.join(job_dir, "diff_workspace")
        model_extracted_dir = os.path.join(diff_workspace_dir, "model_extracted")
        user_extracted_dir = os.path.join(diff_workspace_dir, "user_extracted")
        
        # Create directories
        os.makedirs(input_dir, exist_ok=True)
        os.makedirs(extracted_dir, exist_ok=True)
        os.makedirs(model_output_dir, exist_ok=True)
        os.makedirs(model_extracted_dir, exist_ok=True)
        os.makedirs(user_extracted_dir, exist_ok=True)
        
        # Save uploaded files to input directory
        saved_files = []
        for index, image in enumerate(images):
            filename = image.filename if image.filename else f"upload_{index}.png"
            file_path = os.path.join(input_dir, filename)
            
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(image.file, buffer)
            saved_files.append(filename)
            
        # Create Job record in the database using the readable job_id
        new_job = Job(
            job_id=job_id,
            user_prompt=user_prompt,
            description=None,
            tags=None,
            status="pending"
        )
        db.add(new_job)
        db.commit()
        
        print(f"[SUCCESS] Job created: {job_id}")
                
        return JSONResponse(content={
            "job_id": job_id,
            "folder_name": job_id,
            "status": "pending",
            "message": "Job created successfully",
            "saved_files": saved_files
        })
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to create job: {str(e)}")
