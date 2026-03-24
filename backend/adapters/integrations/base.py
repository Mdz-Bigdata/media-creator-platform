from __future__ import annotations

from abc import ABC, abstractmethod


class IntegrationAdapter(ABC):
    integration_name: str

    @abstractmethod
    def sync(self) -> bool:
        raise NotImplementedError
