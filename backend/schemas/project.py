from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import Field

from models.project import ProjectStatus, ProjectType
from schemas.common import SchemaBase, TimestampedResource


class ProjectSchema(TimestampedResource):
    """Phase 1 project contract."""

    name: str
    description: Optional[str] = None
    status: ProjectStatus = ProjectStatus.PENDING
    project_type: ProjectType = ProjectType.DEFAULT
    processing_config: Dict[str, Any] = Field(default_factory=dict)
    project_metadata: Dict[str, Any] = Field(default_factory=dict)


class ProjectCreate(SchemaBase):
    """Legacy create contract kept for compatibility."""

    name: str
    description: Optional[str] = None
    project_type: ProjectType = ProjectType.DEFAULT
    status: ProjectStatus = ProjectStatus.PENDING
    source_url: Optional[str] = None
    source_file: Optional[str] = None
    settings: Dict[str, Any] = Field(default_factory=dict)


class ProjectUpdate(SchemaBase):
    """Legacy update contract kept for compatibility."""

    name: Optional[str] = None
    description: Optional[str] = None
    project_type: Optional[ProjectType] = None
    status: Optional[ProjectStatus] = None
    source_url: Optional[str] = None
    source_file: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None
    processing_config: Optional[Dict[str, Any]] = None


class ProjectResponse(SchemaBase):
    """Legacy project response contract kept for compatibility."""

    id: str
    name: str
    description: Optional[str] = None
    project_type: ProjectType
    status: ProjectStatus
    source_url: Optional[str] = None
    source_file: Optional[str] = None
    video_path: Optional[str] = None
    thumbnail: Optional[str] = None
    settings: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    total_clips: int = 0
    total_collections: int = 0
    total_tasks: int = 0
    clips: Optional[List[Dict[str, Any]]] = None
    collections: Optional[List[Dict[str, Any]]] = None


class ProjectFilter(SchemaBase):
    """Legacy list filter contract kept for compatibility."""

    status: Optional[str] = None
    project_type: Optional[str] = None
    search: Optional[str] = None


class ProjectListResponse(SchemaBase):
    """Legacy paginated list contract kept for compatibility."""

    items: List[ProjectResponse] = Field(default_factory=list)
    pagination: Dict[str, Any] = Field(default_factory=dict)
