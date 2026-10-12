import os
import sys
import asyncio
from dotenv import load_dotenv

# Ensure backend directory is in path
sys.path.append("d:/shopify/backend")

load_dotenv(dotenv_path="d:/shopify/.env")

from routes.generate import run_generation_pipeline
from db import SessionLocal
from models.job import Job, JobFile

async def main():
    job_id = "test-job-pipeline-run"
    
    # Clean up existing test job if any
    db = SessionLocal()
    try:
        db.query(Job).filter(Job.job_id == job_id).delete()
        db.query(JobFile).filter(JobFile.job_id == job_id).delete()
        db.commit()
    except Exception as e:
        print(f"Cleanup warning: {e}")
        db.rollback()
        
    # Create test job row in db
    from config import settings
    test_job = Job(
        job_id=job_id,
        user_prompt="Create a clean, fully responsive, and highly customizable Shopify section.",
        description="Testing Generator",
        status="processing",
        system_prompt_version=settings.SYSTEM_PROMPT_VERSION,
    )
    db.add(test_job)
    db.commit()
    
    image_path = "d:/shopify/storage/jobs/260605-184731-shopify-liquid-master-84d0/input/pasted-image-1780665342287-1.png"
    if not os.path.exists(image_path):
        print(f"Image not found at {image_path}, using dummy bytes")
        image_bytes = b"dummy_image_data"
        filename = "dummy.png"
    else:
        print(f"Found image at {image_path}, size: {os.path.getsize(image_path)} bytes")
        with open(image_path, "rb") as f:
            image_bytes = f.read()
        filename = "pasted-image-1780665342287-1.png"
        
    print("Starting pipeline run...")
    try:
        await run_generation_pipeline(
            job_id=job_id,
            component_image_bytes=image_bytes,
            section_image_bytes=None,
            user_prompt="Create a simple call-to-action banner for a Shopify theme with customizable background color and heading.",
            saved_files=[filename],
            component_filename=filename,
            section_filename=None
        )
        
        # Verify job is done in db and files were written
        db.expire_all()
        job = db.query(Job).filter(Job.job_id == job_id).first()
        print(f"Pipeline finished! Job status: {job.status if job else 'NOT FOUND'}")
        print(f"Job Description: {job.description if job else 'N/A'}")
        print(f"Job Cost: {job.total_cost_usd if job else 'N/A'}")
        
        files = db.query(JobFile).filter(JobFile.job_id == job_id).all()
        print(f"Generated {len(files)} files in database:")
        for f in files:
            print(f"  - {f.file_name} ({len(f.content)} chars)")
            
    except Exception as e:
        print("Pipeline failed with exception:")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(main())
