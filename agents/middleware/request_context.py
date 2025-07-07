# middleware.py
import uuid
from contextvars import ContextVar

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

# Define context variables for each header
request_id_context: ContextVar[str] = ContextVar("request_id", default="")
correlation_id_context: ContextVar[str] = ContextVar("correlation_id", default="")
tenant_id_context: ContextVar[str] = ContextVar("tenant_id", default="")


# Middleware to extract request ID from headers
class RequestContext(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        correlation_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
        tenant_id = request.headers.get("X-Tenant-ID", "unknown-tenant")

        request_id_context.set(request_id)
        correlation_id_context.set(correlation_id)
        tenant_id_context.set(tenant_id)

        response = await call_next(request)

        response.headers["X-Request-ID"] = str(uuid.uuid4())
        response.headers["X-Correlation-ID"] = correlation_id
        response.headers["X-Tenant-ID"] = tenant_id
        return response
