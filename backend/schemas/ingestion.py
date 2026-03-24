from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import Field

from models.source_asset import IngestionStatus
from schemas.common import TimestampedResource


class SourceAssetSchema(TimestampedResource):
    """Phase 1 ingestion/source asset contract."""

    project_id: str
    ingestion_status: IngestionStatus = IngestionStatus.PENDING
    metadata_json: Dict[str, Any] = Field(default_factory=dict)
    external_id: Optional[str] = None
    source_type: Optional[str] = None
