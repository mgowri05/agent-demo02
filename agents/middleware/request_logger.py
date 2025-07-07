# middleware.py
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from agents.utils.logging_helper import LoggingHelper


# Middleware to log request and response details
class RequestLogger(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Log request start and get start time
        start_time = LoggingHelper.log_request_start(request)

        try:
            # Process the request
            response = await call_next(request)

            # Log request completion
            process_time_ms = LoggingHelper.log_request_end(
                request, response, start_time
            )

            # Add processing time to response headers
            response.headers["X-Process-Time"] = str(process_time_ms)

            return response

        except Exception as e:
            # Log request error
            LoggingHelper.log_request_error(request, e, start_time)
            raise
