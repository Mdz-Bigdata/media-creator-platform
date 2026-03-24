"""Phase 1 ingestion service."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from adapters.sources.bilibili import BilibiliSourceAdapter
from adapters.sources.douyin import DouyinSourceAdapter
from adapters.sources.local import LocalSourceAdapter
from adapters.sources.youtube import YouTubeSourceAdapter
from adapters.sources.base import SourceIngestResult
from models.job import Job, JobStatus
from models.project import Project
from models.source_asset import IngestionStatus, SourceAsset


class ProjectNotFoundError(ValueError):
    """Raised when ingestion is requested for a missing project."""


class UnsupportedSourcePlatformError(ValueError):
    """Raised when the requested source platform is not supported."""


class IngestionService:
    """Coordinates source ingestion contract handling for Phase 1."""

    _adapters = {
        "youtube": YouTubeSourceAdapter,
        "bilibili": BilibiliSourceAdapter,
        "douyin": DouyinSourceAdapter,
        "local": LocalSourceAdapter,
    }

    def import_url(self, db: Session, project_id: str, platform: str, url: str) -> Dict[str, Any]:
        project = db.query(Project).filter(Project.id == project_id).first()
        if project is None:
            raise ProjectNotFoundError(f"Project not found: {project_id}")

        adapter = self._resolve_adapter(platform)
        ingest_result = adapter.ingest(url)

        job = Job(
            project_id=project_id,
            status=JobStatus.QUEUED,
            progress=0.0,
            input_json={
                "platform": platform,
                "url": url,
            },
            output_json={},
        )
        db.add(job)
        db.flush()

        source_asset = SourceAsset(
            project_id=project_id,
            ingestion_status=self._map_ingestion_status(ingest_result.status),
            metadata_json={
                "platform": ingest_result.source_type,
                "source_uri": ingest_result.source_uri,
                "status": ingest_result.status,
                "error_code": ingest_result.error_code,
                "error_message": ingest_result.error_message,
                **ingest_result.metadata,
            },
        )
        db.add(source_asset)

        if ingest_result.status in {"not_enabled", "failed"}:
            job.status = JobStatus.FAILED
            job.error_code = ingest_result.error_code or "INGESTION_FAILED"
            job.error_message = ingest_result.error_message or "Source ingestion failed."
            job.error_details_json = {
                "platform": platform,
                "url": ingest_result.source_uri,
                "source_asset_status": ingest_result.status,
            }

        db.commit()
        db.refresh(job)

        return {
            "job_id": str(job.id),
            "status": job.status.value,
            "status_url": f"/api/v1/jobs/{job.id}",
            "project_id": project_id,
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

    def _resolve_adapter(self, platform: str):
        adapter_cls = self._adapters.get(platform)
        if adapter_cls is None:
            raise UnsupportedSourcePlatformError(f"Unsupported source platform: {platform}")
        return adapter_cls()

    @staticmethod
    def _map_ingestion_status(status: str) -> IngestionStatus:
        status_map = {
            "pending": IngestionStatus.PENDING,
            "running": IngestionStatus.RUNNING,
            "success": IngestionStatus.SUCCESS,
            "failed": IngestionStatus.FAILED,
            "not_enabled": IngestionStatus.NOT_ENABLED,
        }
        return status_map.get(status, IngestionStatus.FAILED)
