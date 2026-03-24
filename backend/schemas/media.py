from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import Field

from schemas.common import TimestampedResource


class MediaAssetSchema(TimestampedResource):
    """Phase 1 media asset contract."""

    project_id: str
    source_asset_id: Optional[str] = None
    metadata_json: Dict[str, Any] = Field(default_factory=dict)
