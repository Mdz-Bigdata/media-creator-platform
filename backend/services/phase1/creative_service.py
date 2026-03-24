"""Phase 1 creative service implementation."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from models.creative_artifact import CreativeArtifact
from models.insight import Insight
from models.job import Job, JobStatus
from models.project import Project


class CreativeService:
    """Coordinates minimal creative generation flows for Phase 1."""

    def submit_copywriting_job(self, db: Session, project_id: str, insight_id: str) -> Dict[str, Any]:
        project = db.query(Project).filter(Project.id == project_id).first()
        if project is None:
            raise ValueError(f"Project not found: {project_id}")

        insight = db.query(Insight).filter(Insight.id == insight_id).first()
        if insight is None or insight.project_id != project_id:
            raise ValueError(f"Insight not found for project: {insight_id}")

        job = Job(
            project_id=project_id,
            status=JobStatus.QUEUED,
            progress=0.0,
            input_json={
                "task": "copywriting",
                "insight_id": insight_id,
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
        }

    def process_copywriting_job(
        self,
        db: Session,
        *,
        job_id: str,
        project_id: str,
        insight_id: str,
    ) -> Dict[str, Any]:
        job = db.query(Job).filter(Job.id == job_id, Job.project_id == project_id).first()
        if job is None:
            raise ValueError(f"Job not found: {job_id}")

        try:
            insight = db.query(Insight).filter(Insight.id == insight_id).first()
            if insight is None or insight.project_id != project_id:
                raise ValueError(f"Insight not found for project: {insight_id}")

            job.status = JobStatus.RUNNING
            job.progress = 0.5

            artifact = CreativeArtifact(
                project_id=project_id,
                artifact_type="copywriting",
                content_json={
                    "text": f"Phase 1 copywriting draft based on insight {insight_id}",
                },
                metadata_json={
                    "insight_id": insight_id,
                    "job_id": job_id,
                    "generator": "phase1-minimal",
                },
            )
            db.add(artifact)
            db.flush()

            job.status = JobStatus.SUCCESS
            job.progress = 1.0
            job.output_json = {
                "artifact_id": str(artifact.id),
                "artifact_type": artifact.artifact_type,
            }
            job.error_code = None
            job.error_message = None
            job.error_details_json = None
            db.commit()
            db.refresh(job)

            return {
                "job_id": str(job.id),
                "project_id": project_id,
                "status": job.status.value,
                "artifact_id": str(artifact.id),
            }
        except Exception as exc:
            db.rollback()
            job.status = JobStatus.FAILED
            job.progress = 1.0
            job.error_code = "COPYWRITING_FAILED"
            job.error_message = str(exc)
            job.error_details_json = {"insight_id": insight_id}
            db.commit()
            db.refresh(job)
            raise
