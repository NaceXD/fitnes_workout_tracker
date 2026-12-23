from redis.asyncio import Redis
from redis.asyncio.retry import Retry
from redis.backoff import ExponentialBackoff, NoBackoff

from app.config import settings

redis_client = Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    db=settings.redis_db,
    decode_responses=True,
    socket_connect_timeout=2.0,
    socket_timeout=2.0,
    retry=Retry(ExponentialBackoff(cap=1.0), 2),
    retry_on_error=[ConnectionError, TimeoutError],
    health_check_interval=30,
)

redis_health_client = Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    db=settings.redis_db,
    decode_responses=True,
    socket_connect_timeout=0.5,
    socket_timeout=0.5,
    retry=Retry(NoBackoff(), 0),
    retry_on_error=[],
)


def get_redis():
    return redis_client


def get_redis_health() -> Redis:
    return redis_health_client


async def close_redis():
    await redis_client.aclose()
    await redis_health_client.aclose()
