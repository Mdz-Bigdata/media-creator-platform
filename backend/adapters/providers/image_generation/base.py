from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ImageGenerationResult:
    image_uri: str
    metadata: dict[str, Any] = field(default_factory=dict)


class ImageGenerationProviderAdapter(ABC):
    provider_name: str

    @abstractmethod
    def generate(self, prompt: str) -> ImageGenerationResult:
        raise NotImplementedError
