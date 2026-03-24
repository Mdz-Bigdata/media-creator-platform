from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class TranscriptionResult:
    text: str
    language: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class TranscriptionProviderAdapter(ABC):
    provider_name: str

    @abstractmethod
    def transcribe(self, media_uri: str) -> TranscriptionResult:
        raise NotImplementedError
