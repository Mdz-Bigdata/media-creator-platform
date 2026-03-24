"""API response envelope helpers."""

from typing import Any, Dict, Optional


def success_response(
    data: Any = None,
    *,
    meta: Optional[Dict[str, Any]] = None,
    correlation_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a successful API response envelope."""
    response_meta: Dict[str, Any] = dict(meta or {})
    if correlation_id:
        response_meta["correlation_id"] = correlation_id

    return {
        "success": True,
        "data": data,
        "error": None,
        "meta": response_meta,
    }


def error_response(
    error: Any,
    *,
    data: Any = None,
    meta: Optional[Dict[str, Any]] = None,
    correlation_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a failed API response envelope."""
    response_meta: Dict[str, Any] = dict(meta or {})
    if correlation_id:
        response_meta["correlation_id"] = correlation_id

    return {
        "success": False,
        "data": data,
        "error": error,
        "meta": response_meta,
    }
