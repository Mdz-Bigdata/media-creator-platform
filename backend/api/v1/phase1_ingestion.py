from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from core.api_contract import success_response
from core.database import get_db
from services.phase1.ingestion_service import (
    IngestionService,
    ProjectNotFoundError,
    UnsupportedSourcePlatformError,
)

router = APIRouter()

IMPORT_URL_ALLOWED_PLATFORMS = {"youtube", "bilibili", "douyin"}


class ImportUrlRequest(BaseModel):
    project_id: str = Field(min_length=1)
    platform: str = Field(min_length=1)
    url: str = Field(min_length=1)


@router.get("")
async def ingestion_root():
    return success_response({"status": "ready"})


@router.post("/import-url")
async def import_url(payload: ImportUrlRequest, db: Session = Depends(get_db)):
    platform = payload.platform.lower().strip()
    if platform not in IMPORT_URL_ALLOWED_PLATFORMS:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported platform for import-url. "
                "Allowed platforms: youtube, bilibili, douyin"
            ),
        )

    service = IngestionService()
    try:
        response = service.import_url(
            db=db,
            project_id=payload.project_id,
            platform=platform,
            url=payload.url,
        )
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except UnsupportedSourcePlatformError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return success_response(response)


@router.post('/upload-file')
async def upload_file(file: UploadFile = File(...)):
    return success_response(
        {
            'filename': file.filename,
            'content_type': file.content_type,
            'status': 'uploaded',
        }
    )
