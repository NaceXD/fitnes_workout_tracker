import structlog
from redis.exceptions import RedisError

from app.infrastructure.protocols import RedisLike

logger = structlog.get_logger(__name__)


class RedisCache:
    def __init__(self, redis: RedisLike) -> None:
        self._redis = redis

    async def get(self, key: str) -> str | None:
        try:
            return await self._redis.get(name=key)
        except RedisError as e:
            logger.warning("cache.redis_error", operation="get", key=key, error=str(e))
            return None

    async def set(self, key: str, value: str, ttl: int) -> None:
        try:
            await self._redis.set(name=key, value=value, ex=ttl)
        except RedisError as e:
            logger.warning("cache.redis_error", operation="set", key=key, error=str(e))

    async def delete_pattern(self, pattern: str) -> int:
        try:
            keys = [k async for k in self._redis.scan_iter(match=pattern)]
            if not keys:
                return 0
            else:
                return await self._redis.delete(*keys)
        except RedisError as e:
            logger.warning(
                "cache.redis_error", operation="delete_pattern", pattern=pattern, error=str(e)
            )
            return 0
