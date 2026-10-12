"""
Cost Routes — cost reporting endpoints.

Endpoints:
  GET /cost/summary         — All-time totals broken down by AI provider
  GET /cost/jobs             — Per-job cost rollup list (all jobs)
  Per-job step breakdown: GET /jobs/{job_id}/cost on the jobs router (not a duplicate)
"""

import traceback
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from db import get_session
from models.job import Job
from models.cost_log import CostLog

router = APIRouter()


@router.get("/summary")
async def cost_summary(db: Session = Depends(get_session)):
    """All-time totals broken down by AI model/provider."""
    try:
        # Aggregate cost_logs by model
        results = (
            db.query(
                CostLog.model,
                func.sum(CostLog.input_tokens).label("total_input_tokens"),
                func.sum(CostLog.output_tokens).label("total_output_tokens"),
                func.sum(CostLog.cost_usd).label("total_cost"),
                func.count(CostLog.log_id).label("call_count"),
            )
            .group_by(CostLog.model)
            .all()
        )
        
        by_model = {}
        grand_total_cost = 0.0
        grand_total_tokens = 0
        
        for row in results:
            model_name = row[0]
            total_input = int(row[1] or 0)
            total_output = int(row[2] or 0)
            total_cost = float(row[3] or 0.0)
            call_count = int(row[4] or 0)
            
            by_model[model_name] = {
                "input_tokens": total_input,
                "output_tokens": total_output,
                "total_cost_usd": round(total_cost, 6),
                "call_count": call_count,
            }
            grand_total_cost += total_cost
            grand_total_tokens += total_input + total_output
        
        # Count total jobs
        total_jobs = db.query(func.count(Job.job_id)).scalar() or 0
        
        return JSONResponse(content={
            "total_cost_usd": round(grand_total_cost, 6),
            "total_tokens": grand_total_tokens,
            "total_jobs": total_jobs,
            "by_model": by_model,
        })
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs")
async def cost_per_job(db: Session = Depends(get_session)):
    """Per-job cost list — join jobs + cost_logs, return per-job totals."""
    try:
        jobs = db.query(Job).order_by(desc(Job.created_at)).all()
        
        result = []
        for job in jobs:
            # Get cost logs for this job
            cost_logs = db.query(CostLog).filter(CostLog.job_id == job.job_id).all()
            
            total_cost = sum(float(cl.cost_usd or 0) for cl in cost_logs)
            total_tokens = sum((cl.input_tokens or 0) + (cl.output_tokens or 0) for cl in cost_logs)
            
            result.append({
                "job_id": job.job_id,
                "status": job.status,
                "user_prompt": job.user_prompt,
                "total_cost_usd": round(total_cost, 6),
                "total_tokens": total_tokens,
                "steps_count": len(cost_logs),
                "created_at": job.created_at.isoformat() if job.created_at else None,
            })
        
        return JSONResponse(content={"jobs": result})
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
