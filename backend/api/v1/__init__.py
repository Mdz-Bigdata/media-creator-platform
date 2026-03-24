"""
API v1 package for FastAPI routes.
统一管理所有API路由
"""

from fastapi import APIRouter

from .bilibili_simple import router as bilibili_router
from .clips_simple import router as clips_router
from .collections_simple import router as collections_router
from .files import router as files_router
from .health import router as health_router
from .media_creator import router as media_creator_router
from .phase1_creative import project_router as phase1_creative_project_router
from .phase1_creative import router as phase1_creative_router
from .phase1_editing import router as phase1_editing_router
from .phase1_ingestion import router as phase1_ingestion_router
from .phase1_intelligence import router as phase1_intelligence_router
from .phase1_jobs import router as phase1_jobs_router
from .phase1_media import router as phase1_media_router
from .phase1_projects import router as phase1_projects_router
from .phase1_transcript import router as phase1_transcript_router
from .phase1_ws import router as phase1_ws_router
from .projects_simple import router as projects_router
from .settings import router as settings_router
from .upload import router as upload_router

api_router = APIRouter()

api_router.include_router(health_router, prefix="/health", tags=["health"])
api_router.include_router(settings_router, prefix="/settings", tags=["settings"])
api_router.include_router(bilibili_router, prefix="/bilibili", tags=["bilibili"])
api_router.include_router(files_router)
api_router.include_router(media_creator_router, prefix="/media-creator", tags=["media-creator"])
api_router.include_router(upload_router)

# Phase 1 project-centered routes
api_router.include_router(phase1_projects_router, prefix="/projects", tags=["phase1-projects"])
# Keep legacy project subpaths available under /projects/* for backward compatibility.
# phase1_projects_router is mounted first so its create/list handlers remain authoritative.
api_router.include_router(projects_router, prefix="/projects", tags=["legacy-projects"])
api_router.include_router(
    phase1_creative_project_router,
    prefix="/projects",
    tags=["phase1-project-creative"],
)
api_router.include_router(phase1_ingestion_router, prefix="/ingestion", tags=["phase1-ingestion"])
api_router.include_router(phase1_media_router, prefix="/media", tags=["phase1-media"])
api_router.include_router(phase1_transcript_router, prefix="/transcript", tags=["phase1-transcript"])
api_router.include_router(phase1_intelligence_router, prefix="/intelligence", tags=["phase1-intelligence"])
api_router.include_router(phase1_creative_router, prefix="/creative", tags=["phase1-creative"])
api_router.include_router(phase1_editing_router, prefix="/editing", tags=["phase1-editing"])
api_router.include_router(phase1_jobs_router, prefix="/jobs", tags=["phase1-jobs"])
api_router.include_router(phase1_ws_router, prefix="/ws", tags=["phase1-ws"])

# Temporary legacy compatibility routes
api_router.include_router(clips_router, prefix="/legacy/clips", tags=["legacy-clips"])
api_router.include_router(collections_router, prefix="/legacy/collections", tags=["legacy-collections"])

__all__ = ["api_router"]
