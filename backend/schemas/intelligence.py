from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import Field

from schemas.common import TimestampedResource


class InsightSchema(TimestampedResource):
    """Phase 1 intelligence/insight contract."""

    project_id: str
    summary: Optional[str] = None
    metadata_json: Dict[str, Any] = Field(default_factory=dict)
