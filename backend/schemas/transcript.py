from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import Field

from schemas.common import TimestampedResource


class TranscriptAssetSchema(TimestampedResource):
    """Phase 1 transcript contract."""

    project_id: str
    source_asset_id: Optional[str] = None
    transcript_text: Optional[str] = None
    metadata_json: Dict[str, Any] = Field(default_factory=dict)
