"""Phase 1 ingestion Celery task stubs."""

from __future__ import annotations

from typing import Any, Dict

from core.celery_app import celery_app


def build_job_progress_event(
    job_id: str,
    project_id: str,
    status: str,
    progress_percent: int,
    message: str,
) -> Dict[str, Any]:
    """Build the standard websocket job progress payload."""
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


@celery_app.task(name="backend.tasks.phase1_ingestion.run_phase1_ingestion")
def run_phase1_ingestion(job_id: str, project_id: str) -> Dict[str, Any]:
    """Minimal Phase 1 ingestion task placeholder."""
    return {
        "job_id": job_id,
        "project_id": project_id,
        "status": "running",
    }
