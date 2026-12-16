from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import api_router
from app.exceptions import AppError

app = FastAPI(title="Fitness Workout Tracker")
app.include_router(api_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": str(exc)},
    )
