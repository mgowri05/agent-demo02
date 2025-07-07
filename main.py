from contextlib import asynccontextmanager
from os import getenv

import sentry_sdk
from fastapi import FastAPI, status

from agents.utils.config import Settings
from agents.utils.logger import logger
from agents.middleware.exception_handler import register_exception_handlers
from agents.middleware.request_context import RequestContext
from agents.middleware.request_logger import RequestLogger
from agents.schemas.health_check import HealthCheck
from agents.routers import (
    agents,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        if getenv("ENV", "dev") != "dev":
            await setup_sentry()
        yield
    except Exception as e:
        logger.error(f"Error initializing application: {e}", exc_info=True)
        raise e


async def setup_sentry():
    logger.info("Sentry initialized")
    sentry_sdk.init(
        dsn=Settings().SENTRY_DSN,
        # Set traces_sample_rate to 1.0 to capture 100%
        # of transactions for performance monitoring.
        traces_sample_rate=1.0,
        # Set profiles_sample_rate to 1.0 to profile 100%
        # of sampled transactions.
        # We recommend adjusting this value in production.
        profiles_sample_rate=1.0,
        environment=getenv("ENV", "dev"),
    )


app = FastAPI(lifespan=lifespan)

# Register exception handlers
register_exception_handlers(app)

# CORS configuration is not needed as
# our agents will only be accessed as internal service
app.add_middleware(RequestLogger)
app.add_middleware(RequestContext)

app.include_router(agents.router)


@app.get(
    "/health",
    tags=["healthcheck"],
    summary="Perform a Health Check",
    response_description="Return HTTP Status Code 200 (OK)",
    status_code=status.HTTP_200_OK,
    response_model=HealthCheck,
)
def get_health() -> HealthCheck:
    """
    ## Perform a Health Check
    Endpoint to perform a healthcheck on. This endpoint can primarily be used Docker
    to ensure a robust container orchestration and management is in place. Other
    services which rely on proper functioning of the API service will not deploy if this
    endpoint returns any other HTTP status code except 200 (OK).
    Returns:
        HealthCheck: Returns a JSON response with the health status
    """
    return HealthCheck(status="OK")
