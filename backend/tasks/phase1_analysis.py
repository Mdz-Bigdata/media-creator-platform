"""Phase 1 analysis Celery task stubs."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from core.celery_app import celery_app
from core.database import SessionLocal
from services.phase1.intelligence_service import IntelligenceService


def _run_analysis_job(db: Session, *, job_id: str, project_id: str) -> Dict[str, Any]:
    service = IntelligenceService()
    return service.mark_analysis_complete(db=db, job_id=job_id, project_id=project_id)


@celery_app.task(name="backend.tasks.phase1_analysis.run_phase1_analysis")
def run_phase1_analysis(job_id: str, project_id: str) -> Dict[str, Any]:
    """Minimal Phase 1 analysis task placeholder."""
    db = SessionLocal()
    try:
        result = _run_analysis_job(db, job_id=job_id, project_id=project_id)
        db.commit()
        return result
    finally:
        db.close()
