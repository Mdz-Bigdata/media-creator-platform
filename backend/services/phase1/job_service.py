"""Phase 1 job orchestration helpers."""

from __future__ import annotations

from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from models.job import Job


class JobService:
    """Builds standardized job payloads for Phase 1 flows."""

    def build_failed_payload(
        self,
        job_id: str,
        error_code: str,
        error_message: str,
        *,
        details: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        return {
            "job": {
                "id": job_id,
                "status": "failed",
            },
            "error": {
                "code": error_code,
                "message": error_message,
                "retryable": False,
                "details": details or {},
            },
        }

    def get_job(self, db: Session, job_id: str) -> Dict[str, Any] | None:
        job = db.query(Job).filter(Job.id == job_id).first()
        if job is None:
            return None

        payload: Dict[str, Any] = {
            "id": str(job.id),
            "project_id": job.project_id,
            "status": job.status.value,
            "progress": job.progress,
            "input": job.input_json or {},
            "output": job.output_json or {},
        }

        if job.error_code:
            payload["error"] = {
                "code": job.error_code,
                "message": job.error_message,
                "retryable": False,
                "details": job.error_details_json or {},
            }
        else:
            payload["error"] = None

        return payload
