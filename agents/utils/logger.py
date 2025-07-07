import logging
import os
import sys
from logging.handlers import RotatingFileHandler

from agents.middleware.request_context import (
    correlation_id_context,
    request_id_context,
    tenant_id_context,
)

LOGGING_FILE = "error.log"

# Set environment variables
env = os.getenv("ENV", "dev")
ENVIRONMENT = env
# XXX FIXME, Capture agent id here
SERVICE_NAME = "AGENTS SERVICE"


class MultiHeaderLogFilter(logging.Filter):
    def filter(self, record):
        # Fetch context variable values dynamically
        record.request_id = request_id_context.get() or "unknown-request-id"
        record.correlation_id = correlation_id_context.get() or "unknown-correlation-id"
        record.tenant_id = tenant_id_context.get() or "unknown-tenant-id"
        return True


class ContextFilter(logging.Filter):
    def filter(self, record):
        record.service_name = SERVICE_NAME
        record.env = ENVIRONMENT
        return True


logger = logging.getLogger("asato")
logger.handlers = []  # Clear any existing handlers
logger.setLevel(logging.DEBUG)
logger.addFilter(ContextFilter())
logger.addFilter(MultiHeaderLogFilter())

# Add this line to prevent propagation to root logger
logger.propagate = False
# Create handlers for logging to the standard output and a file
stdoutHandler = logging.StreamHandler(stream=sys.stdout)
errHandler = RotatingFileHandler(
    LOGGING_FILE, maxBytes=1024 * 1024 * 100, backupCount=15
)
# Set the log levels on the handlers
stdoutHandler.setLevel(logging.DEBUG)
errHandler.setLevel(logging.WARN)

# Create a log format using Log Record attributes
fmt = logging.Formatter(
    "%(asctime)s | %(levelname)s | Service Name: %(service_name)s | Env: %(env)s | "
    "%(filename)s:%(lineno)s | [tenant_id: %(tenant_id)s] | request_id: %(request_id)s "
    "| correlation_id: %(correlation_id)s | %(message)s"
)

# Set the log format on each handler
stdoutHandler.setFormatter(fmt)
errHandler.setFormatter(fmt)

# Add each handler to the Logger object
logger.addHandler(stdoutHandler)
logger.addHandler(errHandler)
