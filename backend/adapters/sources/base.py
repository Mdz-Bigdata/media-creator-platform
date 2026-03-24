from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class SourceIngestResult:
    source_type: str
    source_uri: str
    status: str
    error_code: str | None = None
    error_message: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class SourceAdapter(ABC):
    source_type: str

    @abstractmethod
    def ingest(self, source_uri: str) -> SourceIngestResult:
        raise NotImplementedError
