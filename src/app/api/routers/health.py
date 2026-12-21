from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError

from app.api import RedisDep

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health() -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_200_OK, content={"status": "ok"})


@router.get("/redis")
async def redis_health(redis: RedisDep) -> JSONResponse:
    try:
        await redis.ping()
        return JSONResponse(status_code=status.HTTP_200_OK, content={"redis": "ok"})
    except RedisError:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, content={"redis": "unavailable"}
        )
