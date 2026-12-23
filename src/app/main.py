from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.logging_config import configure_logging

configure_logging()


from app.api import api_router  # noqa: E402
from app.api.middleware import RequestLoggingMiddleware  # noqa: E402
from app.database import engine  # noqa: E402
from app.exceptions import AppError, TooManyRequestsError  # noqa: E402
from app.infrastructure.redis import close_redis  # noqa: E402


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await close_redis()
    await engine.dispose()


app = FastAPI(title="Fitness Workout Tracker", lifespan=lifespan)
app.add_middleware(RequestLoggingMiddleware)
app.include_router(api_router)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    headers = {}
    if isinstance(exc, TooManyRequestsError) and exc.retry_after is not None:
        headers["Retry-After"] = str(exc.retry_after)
    return JSONResponse(
        status_code=exc.status_code, content={"detail": str(exc)}, headers=headers or None
    )
