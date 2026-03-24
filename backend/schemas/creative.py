from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import Field

from schemas.common import TimestampedResource


class CreativeArtifactSchema(TimestampedResource):
    """Phase 1 creative artifact contract."""

    project_id: str
    artifact_type: Optional[str] = None
    content_json: Dict[str, Any] = Field(default_factory=dict)
    metadata_json: Dict[str, Any] = Field(default_factory=dict)
