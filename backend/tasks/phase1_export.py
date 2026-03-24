"""Phase 1 export Celery task stubs."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from core.celery_app import celery_app
from core.database import SessionLocal
from models.job import Job, JobStatus


def _run_phase1_export(db: Session, *, job_id: str, project_id: str) -> Dict[str, Any]:
    job = db.query(Job).filter(Job.id == job_id, Job.project_id == project_id).first()
    if job is None:
        return {
            "job_id": job_id,
            "project_id": project_id,
            "status": "failed",
            "error": {
                "code": "EXPORT_JOB_NOT_FOUND",
                "message": f"Job not found: {job_id}",
            },
        }

    try:
        job.status = JobStatus.SUCCESS
        job.progress = 1.0
        job.output_json = {
            "export_uri": f"phase1://exports/{project_id}/{job_id}",
        }
        job.error_code = None
        job.error_message = None
        job.error_details_json = None
        db.commit()

        return {
            "job_id": job_id,
            "project_id": project_id,
            "status": job.status.value,
        }
    except Exception as exc:
        db.rollback()
        job.status = JobStatus.FAILED
        job.progress = 1.0
        job.error_code = "EXPORT_FAILED"
        job.error_message = str(exc)
        job.error_details_json = {"project_id": project_id, "job_id": job_id}
        db.commit()

        return {
            "job_id": job_id,
            "project_id": project_id,
            "status": "failed",
            "error": {
                "code": "EXPORT_FAILED",
                "message": str(exc),
            },
        }


@celery_app.task(name="backend.tasks.phase1_export.run_phase1_export")
def run_phase1_export(job_id: str, project_id: str) -> Dict[str, Any]:
    """Minimal Phase 1 export task placeholder."""
    db = SessionLocal()
    try:
        return _run_phase1_export(db, job_id=job_id, project_id=project_id)
    finally:
        db.close()
