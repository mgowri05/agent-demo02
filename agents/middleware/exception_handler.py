from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from agents.utils.context import get_request_context
from agents.utils.logging_helper import LoggingHelper


def register_exception_handlers(app: FastAPI):
    """Register all exception handlers to the FastAPI application."""

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        """Handle HTTP exceptions and log them appropriately."""
        status_code = exc.status_code
        detail = str(exc.detail)

        # Get context for response
        context = get_request_context()

        # Log based on status code severity
        log_level = (
            "error"
            if status_code >= 500
            else "warning"
            if status_code >= 400
            else "info"
        )

        LoggingHelper.log_operation(
            "http_exception",
            level=log_level,
            msg=f"HTTP {status_code} Error: {detail} | Path: {request.url.path}",
            extra={"status_code": status_code},
        )

        return JSONResponse(
            status_code=status_code,
            content={"detail": detail, **context},
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handle all unhandled exceptions and log them as errors."""
        # Get context for response
        context = get_request_context()

        # Log the exception with traceback
        LoggingHelper.log_operation(
            "unhandled_exception",
            level="error",
            msg=f"Unhandled exception occurred: {str(exc)} | Path: {request.url.path}",
            exc_info=exc,
        )

        # Return a 500 Internal Server Error response
        return JSONResponse(
            status_code=500,
            content={"detail": "An internal server error occurred", **context},
        )
