"""Phase 1 intelligence service."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from models.insight import Insight
from models.job import Job, JobStatus
from models.project import Project


class IntelligenceService:
    """Coordinates minimal insight extraction behavior for Phase 1."""

    def create_analysis_job(self, db: Session, project_id: str) -> Dict[str, Any]:
        project = db.query(Project).filter(Project.id == project_id).first()
        if project is None:
            raise ValueError(f"Project not found: {project_id}")

        job = Job(
            project_id=project_id,
            status=JobStatus.QUEUED,
            progress=0.0,
            input_json={"task": "analysis"},
            output_json={},
        )
        db.add(job)
        db.commit()
        db.refresh(job)

        return {
            "job_id": str(job.id),
            "status": job.status.value,
            "status_url": f"/api/v1/jobs/{job.id}",
            "project_id": project_id,
        }

    def mark_analysis_complete(self, db: Session, job_id: str, project_id: str) -> Dict[str, Any]:
        job = db.query(Job).filter(Job.id == job_id, Job.project_id == project_id).first()
        if job is None:
            raise ValueError(f"Job not found: {job_id}")

        insight = Insight(
            project_id=project_id,
            summary="Phase 1 insight placeholder",
            metadata_json={"job_id": job_id, "generator": "phase1-minimal"},
        )
        db.add(insight)
        db.flush()

        job.status = JobStatus.SUCCESS
        job.progress = 1.0
        job.output_json = {"insight_id": str(insight.id)}

        db.commit()
        db.refresh(job)

        return {
            "job_id": str(job.id),
            "status": job.status.value,
            "insight_id": str(insight.id),
        }
