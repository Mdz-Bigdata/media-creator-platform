from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import Field

from models.job import JobStatus
from schemas.common import ErrorEnvelope, SchemaBase, TimestampedResource


class JobSchema(TimestampedResource):
    """Phase 1 job model contract."""

    project_id: str
    status: JobStatus = JobStatus.PENDING
    progress: float = Field(default=0.0, ge=0.0, le=1.0)
    input_json: Dict[str, Any] = Field(default_factory=dict)
    output_json: Dict[str, Any] = Field(default_factory=dict)
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    error_details_json: Dict[str, Any] = Field(default_factory=dict)


class AsyncJobResponse(SchemaBase):
    """Standard async job submission response contract."""

    job_id: str
    status: str
    status_url: str
    project_id: str


class JobErrorResponse(ErrorEnvelope):
    """Job-specific alias for standardized errors."""

    pass
