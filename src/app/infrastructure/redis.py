from redis.asyncio import Redis
from redis.asyncio.retry import Retry
from redis.backoff import ExponentialBackoff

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


def get_redis():
    return redis_client


async def close_redis():
    await redis_client.aclose()
