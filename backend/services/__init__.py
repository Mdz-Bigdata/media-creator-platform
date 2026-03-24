"""
Business logic services layer.
Separates business logic from API controllers and data access.
"""
from .exceptions import ServiceError

__all__ = ["BaseService", "ServiceError"]


def __getattr__(name: str):
    """Lazily resolve optional heavy imports without masking import failures."""
    if name == "BaseService":
        from .base import BaseService

        return BaseService
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")