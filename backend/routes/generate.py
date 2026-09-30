"""
Generation Route — POST /generate
Orchestrates the full 5-step AI generation pipeline.

Endpoint:
  POST /generate (multipart/form-data)
    - images: List[UploadFile] (required)
    - user_prompt: str (required) — customization instructions

Pipeline Steps:
  Step 0: Create job folder in Storage/jobs/{job_id}/ + DB row
  Step 1: Image description via LangChain Vision Model
  Step 2: Vector context fetch via LangChain (graceful fallback)
  Step 3: Code generation via LangChain Generation Model
  Step 4: Save files to model_output/ + create model_zip.zip
  Step 5: Update job status to done, save totals

All files stored locally under: Storage/jobs/{job_id}/
"""

import json
import os
import re
import time
import uuid
import traceback
from typing import List
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from db import get_session
from config import settings
from models.job import Job, JobFile, JobTag
from models.cost_log import CostLog
from services.cost_calculator import calculate_cost
from services import image_description, code_generation, zip_handler, storage_service, tag_service

router = APIRouter()


def _extract_section_image_desc(image_desc: str) -> str:
    """Pull full-section context from a combined image description markdown."""
    if not image_desc or "## Full Section Context" not in image_desc:
        return ""
    parts = image_desc.split("## Full Section Context", 1)
    if len(parts) < 2:
        return ""
    section_block = parts[1].split("##", 1)[0].strip()
    return section_block


def _friendly_pipeline_error(exc: Exception) -> str:
    """Map pipeline exceptions to actionable user-facing messages."""
    err_text = str(exc)
    lower = err_text.lower()
    if "429" in err_text or "quota" in lower or "resourceexhausted" in lower or "rate_limit" in lower or "rate limit" in lower:
        return (
            f"Generation failed: API rate limit or quota exceeded for "
            f"{settings.CODE_GEN_PROVIDER}/{settings.CODE_GEN_MODEL}. "
            "Wait a minute and retry, or check your API key billing/quota."
        )
    if "no parseable .liquid" in lower:
        return (
            f"Generation failed: the model did not return valid Shopify Liquid files. "
            f"Check {settings.provider_key_hint(settings.CODE_GEN_PROVIDER)} and "
            f"CODE_GEN_MODEL={settings.CODE_GEN_MODEL} in .env."
        )
    if "api key" in lower or "api_key" in lower or "authentication" in lower or "unauthorized" in lower:
        key_name = settings.provider_key_hint(settings.CODE_GEN_PROVIDER)
        return f"Generation failed: API key for {settings.CODE_GEN_PROVIDER} is missing or invalid. Check {key_name} in your .env file."
    return f"Generation failed: {err_text}"


async def _send_ws_progress(job_id: str, data: dict):
    """Send WebSocket progress update (safe import to avoid circular deps)."""
    try:
        from routes.ws import manager
        await manager.send_progress(job_id, data)
    except Exception:
        pass  # WS is optional


def _log_cost(db: Session, job_id: str, step: str, model: str, input_tokens: int, output_tokens: int = 0) -> float:
    """Log a cost entry to the database and return the cost in USD."""
    cost_usd = calculate_cost(model, input_tokens, output_tokens)
    if not settings.ENABLE_COST_TRACKING:
        return cost_usd

    cost_log = CostLog(
        log_id=str(uuid.uuid4()),
        job_id=job_id,
        step=step,
        model=model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost_usd=cost_usd,
    )
    db.add(cost_log)
    db.flush()

    return cost_usd


async def run_generation_pipeline(
    job_id: str,
    component_image_bytes: bytes | None,
    section_image_bytes: bytes | None,
    user_prompt: str,
    saved_files: List[str],
    component_filename: str | None = None,
    section_filename: str | None = None,
):
    from db import SessionLocal
    db = SessionLocal()
    try:
        total_cost = 0.0
        total_tokens = 0

        print(f"[PIPELINE] Starting background generation for job {job_id}")
        await _send_ws_progress(job_id, {"step": "init", "status": "done", "cost_so_far": 0.0})

        # ── Step 1: Image Description ──────────────────────────────────
        await _send_ws_progress(job_id, {"step": "image_desc", "status": "in_progress", "cost_so_far": total_cost})

        image_desc = ""
        section_image_desc = ""

        if component_image_bytes:
            image_desc, img_in_tokens, img_out_tokens = await image_description.describe_image(
                component_image_bytes,
                section_image_bytes,
                component_filename=component_filename,
                section_filename=section_filename,
            )
            step_cost = _log_cost(db, job_id, "image_desc", settings.IMAGE_DESC_MODEL, img_in_tokens, img_out_tokens)
            total_cost += step_cost
            total_tokens += img_in_tokens + img_out_tokens

            # Update job in db
            db.query(Job).filter(Job.job_id == job_id).update({Job.image_description: image_desc})
            db.commit()

            if section_image_bytes:
                section_image_desc = _extract_section_image_desc(image_desc)

            print(f"[PIPELINE] Step 1 done — Image described ({img_in_tokens}+{img_out_tokens} tokens, ${step_cost:.4f})")

        await _send_ws_progress(job_id, {"step": "image_desc", "status": "done", "cost_so_far": round(total_cost, 6)})

        # ── Step 2: Auto tags (V3) ─────────────────────────────────────
        await _send_ws_progress(job_id, {"step": "tags", "status": "in_progress", "cost_so_far": round(total_cost, 6)})
        try:
            tag_tuples, tag_tokens = await tag_service.generate_tags(user_prompt, image_desc)
            tags = [t[0] for t in tag_tuples]
            step_cost = _log_cost(db, job_id, "tags", settings.EMBEDDING_MODEL, tag_tokens)
            total_cost += step_cost
            total_tokens += tag_tokens
            for tag_name, score in tag_tuples:
                db.add(JobTag(job_id=job_id, tag=tag_name, score=score))
            db.commit()
        except Exception as tag_err:
            print(f"[PIPELINE] Tag generation fallback: {tag_err}")
            tags = ["shopify", "section"]
            db.add(JobTag(job_id=job_id, tag="shopify", score=1.0))
            db.commit()
        await _send_ws_progress(job_id, {"step": "tags", "status": "done", "cost_so_far": round(total_cost, 6)})

        # ── Step 3: Vector context (top-K improvements) ─────────────────
        await _send_ws_progress(job_id, {"step": "vector_fetch", "status": "in_progress", "cost_so_far": round(total_cost, 6)})

        vector_context = ""
        try:
            from services import vector_service
            query_text = f"{image_desc}\n{user_prompt}"
            vector_context, vec_tokens = await vector_service.fetch_context(
                query_text,
                tags=tags,
                top_k=5,
            )
            step_cost = _log_cost(db, job_id, "vector_fetch", settings.EMBEDDING_MODEL, vec_tokens)
            total_cost += step_cost
            total_tokens += vec_tokens
            db.commit()
            print(f"[PIPELINE] Step 3 done — Vector context ({vec_tokens} tokens, ${step_cost:.6f})")
        except Exception as e:
            print(f"[PIPELINE] Step 3 skipped — Vector DB: {e}")
            vector_context = ""

        await _send_ws_progress(job_id, {"step": "vector_fetch", "status": "done", "cost_so_far": round(total_cost, 6)})

        # ── Step 4: Code generation (LangChain + Gemini) ────────────────
        await _send_ws_progress(job_id, {"step": "code_gen", "status": "in_progress", "cost_so_far": round(total_cost, 6)})

        files_dict, gen_in_tokens, gen_out_tokens = await code_generation.generate_code(
            image_desc=image_desc,
            user_prompt=user_prompt,
            vector_context=vector_context,
            section_image_desc=section_image_desc,
        )

        step_cost = _log_cost(db, job_id, "code_gen", settings.CODE_GEN_MODEL, gen_in_tokens, gen_out_tokens)
        total_cost += step_cost
        total_tokens += gen_in_tokens + gen_out_tokens

        if tags:
            files_dict["meta/tags.json"] = json.dumps(tags)

        if image_desc and "meta/description.md" not in files_dict:
            files_dict["meta/description.md"] = f"# Description\n\n{image_desc}"

        has_liquid = any(
            k.endswith(".liquid") and v.strip()
            for k, v in files_dict.items()
        )
        if not has_liquid:
            raise ValueError(
                "Code generation produced no parseable .liquid files. "
                f"Check {settings.provider_key_hint(settings.CODE_GEN_PROVIDER)} and CODE_GEN_MODEL in .env."
            )

        print(f"[PIPELINE] Step 4 done — Code generated ({gen_in_tokens}+{gen_out_tokens} tokens, ${step_cost:.4f}), {len(files_dict)} files")
        await _send_ws_progress(job_id, {"step": "code_gen", "status": "done", "cost_so_far": round(total_cost, 6)})

        # ── Step 4: Save files locally + create ZIP ────────────────────
        await _send_ws_progress(job_id, {"step": "packaging", "status": "in_progress", "cost_so_far": round(total_cost, 6)})

        # Save individual files to model_output/
        storage_service.save_model_output_files(job_id, files_dict)

        # Create and save model_zip.zip
        zip_bytes = zip_handler.create_zip(files_dict)
        try:
            storage_service.save_model_zip(job_id, zip_bytes)
        except FileExistsError:
            pass

        # Save generated files into the database (job_files table)
        for filepath, content in files_dict.items():
            ext = filepath.split('.')[-1]
            job_file = JobFile(
                job_id=job_id,
                file_name=filepath,
                file_type=ext,
                content=content,
                version=1
            )
            db.add(job_file)

        print(f"[PIPELINE] Step 4 done — Files saved to Storage/jobs/{job_id}/ ({len(zip_bytes)} bytes) and DB")
        await _send_ws_progress(job_id, {"step": "packaging", "status": "done", "cost_so_far": round(total_cost, 6)})

        # Set a clean descriptive title based on tags
        meaningful_tags = [t for t in tags if t != "shopify"]
        title = f"{meaningful_tags[0].title()} Section" if meaningful_tags else "Shopify Section"

        # ── Step 5: Finalize ───────────────────────────────────────────
        db.query(Job).filter(Job.job_id == job_id).update({
            Job.status: "done",
            Job.tags: tags,
            Job.description: title,
            Job.total_cost_usd: total_cost,
            Job.total_tokens: total_tokens,
        })
        db.commit()

        if total_cost > settings.MAX_COST_PER_JOB_USD:
            print(
                f"[PIPELINE] WARNING: Job {job_id} cost ${total_cost:.4f} exceeds "
                f"MAX_COST_PER_JOB_USD=${settings.MAX_COST_PER_JOB_USD}"
            )

        print(f"[SUCCESS] Job {job_id} completed — ${total_cost:.4f} total, {total_tokens} tokens")

        await _send_ws_progress(job_id, {
            "step": "complete",
            "status": "done",
            "files": files_dict,
            "total_cost": round(total_cost, 6),
            "total_tokens": total_tokens,
        })

    except Exception as e:
        traceback.print_exc()
        try:
            friendly = _friendly_pipeline_error(e)

            db.query(Job).filter(Job.job_id == job_id).update({
                Job.status: "failed",
                Job.description: friendly[:500],
            })
            db.commit()
            await _send_ws_progress(job_id, {
                "step": "error",
                "status": "failed",
                "error": friendly,
            })
        except Exception:
            pass
    finally:
        db.close()


@router.post("")
async def generate_code_endpoint(
    background_tasks: BackgroundTasks,
    images: List[UploadFile] = File(...),
    user_prompt: str = Form(""),
    db: Session = Depends(get_session)
):
    job_id = None
    try:
        # ── Step 0: Create job ──────────────────────────────────────────
        date_str = time.strftime("%y%m%d-%H%M%S")
        prompt_str = user_prompt or ""
        clean_prompt = re.sub(r'[^a-zA-Z0-9\s]', '', prompt_str).strip()
        words = clean_prompt.split()
        slug = "-".join(words[:3]).lower() if words else "job"
        
        # Constrain slug length to 30 characters to prevent path length violations on Windows
        if len(slug) > 30:
            slug = slug[:30].rstrip("-")
        if not slug:
            slug = "job"

        short_hash = uuid.uuid4().hex[:4]
        folder_name = f"{date_str}-{slug}-{short_hash}"
        job_id = folder_name

        # Create all local directories for this job
        storage_service.create_job_dirs(job_id)

        # Save uploaded images to input/
        saved_files = []
        component_image_bytes = None
        section_image_bytes = None
        component_filename = None
        section_filename = None

        for index, image in enumerate(images):
            filename = image.filename if image.filename else f"upload_{index}.png"
            file_bytes = await image.read()

            storage_service.save_component_image(job_id, filename, file_bytes) if index == 0 else \
                storage_service.save_section_image(job_id, filename, file_bytes)
            saved_files.append(filename)

            if index == 0:
                component_image_bytes = file_bytes
                component_filename = filename
            elif index == 1:
                section_image_bytes = file_bytes
                section_filename = filename

        # Create Job record in the database
        new_job = Job(
            job_id=job_id,
            user_prompt=user_prompt,
            description=None,
            tags=None,
            status="processing",
            section_image_provided=section_image_bytes is not None,
            system_prompt_version=settings.SYSTEM_PROMPT_VERSION,
        )
        db.add(new_job)
        db.commit()

        print(f"[PIPELINE] Job created: {job_id}. Queueing generation in background.")

        # Queue the background generation pipeline task
        background_tasks.add_task(
            run_generation_pipeline,
            job_id,
            component_image_bytes,
            section_image_bytes,
            user_prompt,
            saved_files,
            component_filename,
            section_filename,
        )

        return JSONResponse(content={
            "job_id": job_id,
            "folder_name": job_id,
            "status": "processing",
            "message": "Generation started in the background",
            "saved_files": saved_files,
        })

    except Exception as e:
        traceback.print_exc()

        if job_id:
            try:
                job = db.query(Job).filter(Job.job_id == job_id).first()
                if job:
                    job.status = "failed"
                    db.commit()
                await _send_ws_progress(job_id, {
                    "step": "error",
                    "status": "failed",
                    "error": str(e),
                })
            except Exception:
                pass

        raise HTTPException(status_code=500, detail=f"Pipeline initiation failed: {str(e)}")

