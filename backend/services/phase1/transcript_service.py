"""Phase 1 transcript service."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from models.job import Job, JobStatus
from models.project import Project
from models.transcript_asset import TranscriptAsset


class TranscriptService:
    """Coordinates minimal transcription behavior for Phase 1."""

    def create_transcript_job(self, db: Session, project_id: str) -> Dict[str, Any]:
        project = db.query(Project).filter(Project.id == project_id).first()
        if project is None:
            raise ValueError(f"Project not found: {project_id}")

        job = Job(
            project_id=project_id,
            status=JobStatus.QUEUED,
            progress=0.0,
            input_json={"task": "transcript"},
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

    def mark_transcript_complete(self, db: Session, job_id: str, project_id: str) -> Dict[str, Any]:
        job = db.query(Job).filter(Job.id == job_id, Job.project_id == project_id).first()
        if job is None:
            raise ValueError(f"Job not found: {job_id}")

        transcript = TranscriptAsset(
            project_id=project_id,
            transcript_text="Phase 1 transcript placeholder",
            metadata_json={"job_id": job_id, "generator": "phase1-minimal"},
        )
        db.add(transcript)
        db.flush()

        job.status = JobStatus.SUCCESS
        job.progress = 1.0
        job.output_json = {"transcript_asset_id": str(transcript.id)}

        db.commit()
        db.refresh(job)

        return {
            "job_id": str(job.id),
            "status": job.status.value,
            "transcript_asset_id": str(transcript.id),
        }
