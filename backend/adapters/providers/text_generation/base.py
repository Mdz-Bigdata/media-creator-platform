from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class TextGenerationResult:
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


class TextGenerationProviderAdapter(ABC):
    provider_name: str

    @abstractmethod
    def generate(self, prompt: str) -> TextGenerationResult:
        raise NotImplementedError
