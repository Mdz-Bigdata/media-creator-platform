"""Phase 1 editing service."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from models.edit_session import EditSession
from models.job import Job, JobStatus
from models.project import Project


class EditingService:
    """Coordinates minimal edit-session behavior for Phase 1."""

    def create_edit_session_job(self, db: Session, project_id: str) -> Dict[str, Any]:
        project = db.query(Project).filter(Project.id == project_id).first()
        if project is None:
            raise ValueError(f"Project not found: {project_id}")

        job = Job(
            project_id=project_id,
            status=JobStatus.QUEUED,
            progress=0.0,
            input_json={"task": "edit_session"},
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

    def mark_edit_session_ready(self, db: Session, job_id: str, project_id: str) -> Dict[str, Any]:
        job = db.query(Job).filter(Job.id == job_id, Job.project_id == project_id).first()
        if job is None:
            raise ValueError(f"Job not found: {job_id}")

        session = EditSession(
            project_id=project_id,
            status="ready",
            timeline_json={"tracks": [], "clips": []},
            metadata_json={"job_id": job_id, "generator": "phase1-minimal"},
        )
        db.add(session)
        db.flush()

        job.status = JobStatus.SUCCESS
        job.progress = 1.0
        job.output_json = {"edit_session_id": str(session.id)}

        db.commit()
        db.refresh(job)

        return {
            "job_id": str(job.id),
            "status": job.status.value,
            "edit_session_id": str(session.id),
        }

    def create_export_job(self, db: Session, project_id: str, edit_job_id: str) -> Dict[str, Any]:
        project = db.query(Project).filter(Project.id == project_id).first()
        if project is None:
            raise ValueError(f"Project not found: {project_id}")

        edit_job = db.query(Job).filter(Job.id == edit_job_id, Job.project_id == project_id).first()
        if edit_job is None:
            raise ValueError(f"Job not found: {edit_job_id}")

        source_task = (edit_job.input_json or {}).get("task")
        edit_session_id = (edit_job.output_json or {}).get("edit_session_id")
        if (
            edit_job.status != JobStatus.SUCCESS
            or source_task != "edit_session"
            or not edit_session_id
        ):
            raise ValueError("Invalid export source job")

        job = Job(
            project_id=project_id,
            status=JobStatus.QUEUED,
            progress=0.0,
            input_json={
                "task": "export",
                "source_job_id": edit_job_id,
            },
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
            "source_job_id": edit_job_id,
        }
