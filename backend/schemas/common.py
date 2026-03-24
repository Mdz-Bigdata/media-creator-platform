from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field


class SchemaBase(BaseModel):
    """Shared Pydantic configuration for API schemas."""

    model_config = ConfigDict(extra="forbid", from_attributes=True)


class ErrorEnvelope(SchemaBase):
    """Standardized error payload used in API envelopes."""

    code: str
    message: str
    retryable: bool = False
    details: Dict[str, Any] = Field(default_factory=dict)


TItem = TypeVar("TItem")


class ListEnvelope(SchemaBase, Generic[TItem]):
    """Standardized paginated list payload."""

    items: List[TItem] = Field(default_factory=list)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1)
    total: int = Field(default=0, ge=0)
    sort: Optional[str] = None


class TimestampedResource(SchemaBase):
    """Shared resource metadata fields."""

    id: str
    created_at: datetime
    updated_at: datetime
