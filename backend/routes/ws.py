"""
WebSocket Connection Manager — manages real-time progress updates.

Class: ConnectionManager
  - active_connections: dict[str, WebSocket] — maps job_id → WebSocket
  - connect(job_id, websocket) — adds connection
  - disconnect(job_id) — removes connection
  - send_progress(job_id, data: dict) — sends JSON to the connection for that job_id

WebSocket Endpoint:
  - WS /ws/jobs/{job_id}/progress — upgrades connection for live progress

On connect, replays current job state from DB/storage so late clients are not blind.
"""

import traceback
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()


class ConnectionManager:
    """Manages active WebSocket connections for real-time job progress updates."""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, job_id: str, websocket: WebSocket):
        """Accept and register a WebSocket connection for a job."""
        await websocket.accept()
        self.active_connections[job_id] = websocket
        print(f"[WS] Connected: job_id={job_id}")

    def disconnect(self, job_id: str):
        """Remove a WebSocket connection for a job."""
        if job_id in self.active_connections:
            del self.active_connections[job_id]
            print(f"[WS] Disconnected: job_id={job_id}")

    async def send_progress(self, job_id: str, data: dict):
        """
        Send a JSON progress message to the WebSocket for a specific job.
        Silently ignores if no connection exists for the job_id.
        """
        websocket = self.active_connections.get(job_id)
        if websocket:
            try:
                await websocket.send_json(data)
            except Exception as e:
                print(f"[WS] Error sending to job_id={job_id}: {e}")
                self.disconnect(job_id)

    def is_connected(self, job_id: str) -> bool:
        """Check if a WebSocket connection exists for a job."""
        return job_id in self.active_connections


# Global manager instance — imported by other modules
manager = ConnectionManager()


async def _replay_job_state(job_id: str, websocket: WebSocket) -> None:
    """Send current job status/files to a client that connected after pipeline events."""
    from db import SessionLocal
    from models.job import Job
    from services import storage_service

    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.job_id == job_id).first()
        if not job:
            await websocket.send_json({
                "step": "error",
                "status": "failed",
                "error": f"Job not found: {job_id}",
            })
            return

        if job.status == "done":
            files = storage_service.read_job_files_for_editor(job_id)
            if files:
                await websocket.send_json({
                    "step": "complete",
                    "status": "done",
                    "files": files,
                    "total_cost": float(job.total_cost_usd or 0),
                    "total_tokens": job.total_tokens or 0,
                    "replay": True,
                })
            else:
                await websocket.send_json({
                    "step": "replay",
                    "status": "done",
                    "job_status": "done",
                    "message": "Job complete; files not yet available.",
                })
        elif job.status == "failed":
            await websocket.send_json({
                "step": "error",
                "status": "failed",
                "error": "Job generation failed.",
                "replay": True,
            })
        elif job.status == "processing":
            # Determine the likely current step based on database records
            from models.job import JobFile, JobTag
            
            has_files = db.query(JobFile).filter(JobFile.job_id == job_id).first() is not None
            has_tags = db.query(JobTag).filter(JobTag.job_id == job_id).first() is not None
            has_desc = bool(job.image_description and job.image_description.strip())
            
            if has_files:
                current_step = "packaging"
            elif has_tags:
                current_step = "code_gen"
            elif has_desc:
                current_step = "tags"
            else:
                current_step = "image_desc"

            await websocket.send_json({
                "step": current_step,
                "status": "in_progress",
                "job_status": "processing",
                "replay": True,
            })
        else:
            await websocket.send_json({
                "step": "replay",
                "status": job.status,
                "job_status": job.status,
                "replay": True,
            })
    except Exception as e:
        print(f"[WS] Replay failed for {job_id}: {e}")
        traceback.print_exc()
    finally:
        db.close()


@router.websocket("/jobs/{job_id}/progress")
async def websocket_progress(websocket: WebSocket, job_id: str):
    """
    WebSocket endpoint for live generation progress updates.

    Connect to: ws://localhost:8000/ws/jobs/{job_id}/progress
    """
    await manager.connect(job_id, websocket)
    await _replay_job_state(job_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(job_id)
    except Exception:
        traceback.print_exc()
        manager.disconnect(job_id)
