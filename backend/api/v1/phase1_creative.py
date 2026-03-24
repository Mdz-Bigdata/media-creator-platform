from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from core.api_contract import success_response
from core.database import get_db
from models.job import Job, JobStatus
from services.phase1.creative_service import CreativeService
from services.phase1.job_service import JobService
from tasks.phase1_creative import _run_copywriting_job

router = APIRouter()
project_router = APIRouter()


class CopywritingRequest(BaseModel):
    insight_id: str = Field(min_length=1)


@router.get("")
async def creative_root():
    return success_response({"status": "ready"})


@project_router.post("/{project_id}/creative/copywriting")
async def submit_copywriting_job(
    project_id: str,
    payload: CopywritingRequest,
    db: Session = Depends(get_db),
):
    service = CreativeService()
    try:
        response = service.submit_copywriting_job(
            db=db,
            project_id=project_id,
            insight_id=payload.insight_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        _run_copywriting_job(
            db,
            job_id=response["job_id"],
            project_id=project_id,
            insight_id=payload.insight_id,
        )
    except Exception as exc:
        db.rollback()
        failed_job = db.query(Job).filter(Job.id == response["job_id"], Job.project_id == project_id).first()
        if failed_job is not None:
            failed_job.status = JobStatus.FAILED
            failed_job.progress = 1.0
            failed_job.error_code = "COPYWRITING_EXECUTION_FAILED"
            failed_job.error_message = str(exc)
            failed_job.error_details_json = {
                "project_id": project_id,
                "insight_id": payload.insight_id,
                "job_id": response["job_id"],
            }
            db.commit()

    refreshed_payload = JobService().get_job(db=db, job_id=response["job_id"])
    if refreshed_payload is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return success_response(
        {
            "job_id": response["job_id"],
            "status": refreshed_payload["status"],
            "status_url": response["status_url"],
            "project_id": response["project_id"],
        }
    )
