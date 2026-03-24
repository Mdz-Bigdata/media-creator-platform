from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from core.api_contract import success_response
from core.database import get_db
from models.project import Project, ProjectStatus

router = APIRouter()


class ProjectCreateRequest(BaseModel):
    name: str = Field(min_length=1)


@router.post("")
async def create_project(payload: ProjectCreateRequest, db: Session = Depends(get_db)):
    project = Project(name=payload.name, status=ProjectStatus.PENDING)
    db.add(project)
    db.commit()
    db.refresh(project)

    return success_response(
        {
            "id": str(project.id),
            "name": project.name,
            "status": project.status.value,
        }
    )


@router.get("")
async def list_projects(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total = db.query(Project).count()
    offset = (page - 1) * page_size
    projects = (
        db.query(Project)
        .order_by(Project.created_at.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )

    items = [
        {
            "id": str(project.id),
            "name": project.name,
            "status": project.status.value,
        }
        for project in projects
    ]

    return success_response(
        {
            "items": items,
            "page": page,
            "page_size": page_size,
            "total": total,
        }
    )
