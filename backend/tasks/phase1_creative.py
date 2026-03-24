"""Phase 1 creative Celery task stubs."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from core.celery_app import celery_app
from core.database import SessionLocal
from services.phase1.creative_service import CreativeService


def _run_copywriting_job(
    db: Session,
    *,
    job_id: str,
    project_id: str,
    insight_id: str,
) -> Dict[str, Any]:
    service = CreativeService()
    return service.process_copywriting_job(
        db=db,
        job_id=job_id,
        project_id=project_id,
        insight_id=insight_id,
    )


@celery_app.task(name="backend.tasks.phase1_creative.run_phase1_creative")
def run_phase1_creative(job_id: str, project_id: str, insight_id: str | None = None) -> Dict[str, Any]:
    """Minimal Phase 1 creative task placeholder."""
    if insight_id is None:
        return {
            "job_id": job_id,
            "project_id": project_id,
            "status": "queued",
        }

    db = SessionLocal()
    try:
        result = _run_copywriting_job(
            db,
            job_id=job_id,
            project_id=project_id,
            insight_id=insight_id,
        )
        db.commit()
        return result
    finally:
        db.close()
