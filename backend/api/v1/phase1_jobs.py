from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.api_contract import success_response
from core.database import get_db
from services.phase1.job_service import JobService

router = APIRouter()


@router.get("")
async def jobs_root():
    return success_response({"status": "ready"})


@router.get("/{job_id}")
async def get_job(job_id: str, db: Session = Depends(get_db)):
    service = JobService()
    payload = service.get_job(db=db, job_id=job_id)
    if payload is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return success_response(payload)
