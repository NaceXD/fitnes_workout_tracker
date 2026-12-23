from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.logging_config import configure_logging

configure_logging()

import structlog  # noqa: E402

from app.api import api_router  # noqa: E402
from app.api.middleware import RequestLoggingMiddleware  # noqa: E402
from app.database import engine  # noqa: E402
from app.exceptions import AppError, TooManyRequestsError  # noqa: E402
from app.infrastructure.redis import close_redis  # noqa: E402

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("app.startup")
    yield
    logger.info("app.shutdown")
    await close_redis()
    await engine.dispose()


app = FastAPI(title="Fitness Workout Tracker", lifespan=lifespan)
app.add_middleware(RequestLoggingMiddleware)
app.include_router(api_router)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error(
        "unhandled.exception",
        error=exc.__class__.__name__,
        detail=str(exc),
        path=request.url.path,
        method=request.method,
        exc_info=exc,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal Server Error"},
    )


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    logger.warning(
        "app.error",
        error=exc.__class__.__name__,
        status_code=exc.status_code,
        detail=str(exc),
        path=request.url.path,
        method=request.method,
    )
    headers = {}
    if isinstance(exc, TooManyRequestsError) and exc.retry_after is not None:
        headers["Retry-After"] = str(exc.retry_after)
    return JSONResponse(
        status_code=exc.status_code, content={"detail": str(exc)}, headers=headers or None
    )
