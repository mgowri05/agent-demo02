from typing import Any, Dict

from agents.middleware.request_context import (
    correlation_id_context,
    request_id_context,
    tenant_id_context,
)


def get_request_context() -> Dict[str, str]:
    """
    Get all request context variables in a dictionary.

    Returns:
        Dict with request_id, correlation_id, and tenant_id
    """
    return {
        "request_id": request_id_context.get() or "unknown-request-id",
        "correlation_id": correlation_id_context.get() or "unknown-correlation-id",
        "tenant_id": tenant_id_context.get() or "unknown-tenant-id",
    }


def get_request_context_for_logging() -> Dict[str, Any]:
    """
    Get request context as extra parameters for the logger.

    Returns:
        Dict with context variables formatted for logger.extra
    """
    return get_request_context()
