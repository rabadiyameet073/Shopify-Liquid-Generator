"""
WebSocket Connection Manager — manages real-time progress updates.

Class: ConnectionManager
  - active_connections: dict[str, WebSocket] — maps job_id → WebSocket
  - connect(job_id, websocket) — adds connection
  - disconnect(job_id) — removes connection
  - send_progress(job_id, data: dict) — sends JSON to the connection for that job_id

WebSocket Endpoint:
  - WS /ws/jobs/{job_id}/progress — upgrades connection for live progress

Messages pushed by server during generation:
  { "step": "image_desc",   "status": "done",        "cost_so_far": 0.012 }
  { "step": "vector_fetch", "status": "done",        "cost_so_far": 0.013 }
  { "step": "code_gen",     "status": "in_progress", "cost_so_far": 0.013 }
  { "step": "code_gen",     "status": "done",        "cost_so_far": 0.029 }
  { "step": "complete",     "files": { ... },        "total_cost": 0.029 }
"""

from fastapi import APIRouter, WebSocket

router = APIRouter()

# TODO: Implement ConnectionManager class
# TODO: Create global manager instance
# TODO: Implement WS /ws/jobs/{job_id}/progress endpoint
# TODO: Handle disconnection gracefully (client closes browser tab)
