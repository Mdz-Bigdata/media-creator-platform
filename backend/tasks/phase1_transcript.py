"""Phase 1 transcript Celery task stubs."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from core.celery_app import celery_app
from core.database import SessionLocal
from services.phase1.transcript_service import TranscriptService


def _run_transcript_job(db: Session, *, job_id: str, project_id: str) -> Dict[str, Any]:
    service = TranscriptService()
    return service.mark_transcript_complete(db=db, job_id=job_id, project_id=project_id)


@celery_app.task(name="backend.tasks.phase1_transcript.run_phase1_transcript")
def run_phase1_transcript(job_id: str, project_id: str) -> Dict[str, Any]:
    """Minimal Phase 1 transcript task placeholder."""
    db = SessionLocal()
    try:
        result = _run_transcript_job(db, job_id=job_id, project_id=project_id)
        db.commit()
        return result
    finally:
        db.close()
