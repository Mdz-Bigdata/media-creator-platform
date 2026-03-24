from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from core.api_contract import error_response, success_response
from core.database import get_db
from services.phase1.editing_service import EditingService
from services.phase1.job_service import JobService
from tasks.phase1_export import _run_phase1_export

router = APIRouter()


@router.get("")
async def editing_root():
    return success_response({"status": "ready"})


@router.post("/projects/{project_id}/session")
async def create_edit_session(project_id: str, db: Session = Depends(get_db)):
    service = EditingService()
    try:
        response = service.create_edit_session_job(db=db, project_id=project_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        service.mark_edit_session_ready(
            db=db,
            job_id=response["job_id"],
            project_id=project_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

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


@router.post("/projects/{project_id}/export/{job_id}")
async def trigger_export(project_id: str, job_id: str, db: Session = Depends(get_db)):
    service = EditingService()
    try:
        export_job = service.create_export_job(db=db, project_id=project_id, edit_job_id=job_id)
    except ValueError as exc:
        source_invalid = str(exc) == "Invalid export source job"
        status_code = 400 if source_invalid else 404
        error = {
            "code": "EXPORT_FAILED",
            "message": "Phase 1 export failed",
            "retryable": False,
            "details": {
                "job_id": job_id,
                "project_id": project_id,
            },
        }
        return JSONResponse(
            status_code=status_code,
            content=error_response(
                error=error,
                data={
                    "job_id": job_id,
                    "project_id": project_id,
                    "status": "failed",
                    "error": {
                        "code": "EXPORT_INVALID_SOURCE" if source_invalid else "EXPORT_JOB_NOT_FOUND",
                        "message": str(exc),
                    },
                },
            ),
        )

    result = _run_phase1_export(db, job_id=export_job["job_id"], project_id=project_id)

    if result.get("status") != "success":
        error = {
            "code": "EXPORT_FAILED",
            "message": "Phase 1 export failed",
            "retryable": False,
            "details": {
                "job_id": export_job["job_id"],
                "project_id": project_id,
            },
        }
        if result.get("status") == "failed" and result.get("error"):
            error["details"]["worker_error"] = result["error"]

        return JSONResponse(
            status_code=500,
            content=error_response(error=error, data=result),
        )

    return success_response(result)
