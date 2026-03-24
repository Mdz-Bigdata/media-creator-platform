"""Phase 1 realtime event payload helpers."""

from __future__ import annotations

from typing import Any, Dict


class RealtimeService:
    """Builds websocket event payloads aligned to the Phase 1 contract."""

    def build_job_updated_event(
        self,
        project_id: str,
        job_id: str,
        status: str,
        progress_percent: int,
        message: str,
    ) -> Dict[str, Any]:
        return {
            "type": "job.updated",
            "project_id": project_id,
            "job": {
                "id": job_id,
                "status": status,
                "progress": progress_percent,
                "message": message,
            },
        }
