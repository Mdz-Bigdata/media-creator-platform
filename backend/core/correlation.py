"""Correlation ID utilities and middleware helpers."""

from contextvars import ContextVar
from typing import Optional
from uuid import uuid4

from fastapi import Request
from starlette.responses import Response

CORRELATION_ID_HEADER = "X-Correlation-ID"
_correlation_id_ctx: ContextVar[Optional[str]] = ContextVar("correlation_id", default=None)


def new_correlation_id() -> str:
    """Generate a new correlation ID."""
    return str(uuid4())


def set_correlation_id(value: str) -> None:
    """Set correlation ID in request context."""
    _correlation_id_ctx.set(value)


def get_correlation_id() -> Optional[str]:
    """Read correlation ID from request context."""
    return _correlation_id_ctx.get()


def resolve_correlation_id(request: Request) -> str:
    """Get correlation ID from header or create one."""
    incoming = request.headers.get(CORRELATION_ID_HEADER)
    return incoming if incoming else new_correlation_id()


def bind_correlation_id(request: Request, correlation_id: str) -> None:
    """Bind correlation ID to both context and request state."""
    set_correlation_id(correlation_id)
    request.state.correlation_id = correlation_id
    request.state.request_id = correlation_id


def apply_correlation_id(response: Response, correlation_id: str) -> Response:
    """Attach correlation ID to response header."""
    response.headers[CORRELATION_ID_HEADER] = correlation_id
    return response
