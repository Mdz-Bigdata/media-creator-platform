from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import Field

from schemas.common import TimestampedResource


class EditSessionSchema(TimestampedResource):
    """Phase 1 edit session contract."""

    project_id: str
    status: Optional[str] = None
    timeline_json: Dict[str, Any] = Field(default_factory=dict)
    metadata_json: Dict[str, Any] = Field(default_factory=dict)
