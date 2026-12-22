import logging
from typing import Protocol

from redis.exceptions import RedisError

from app.domain.ports import RateLimitResult

logger = logging.getLogger(__name__)


class _RedisLike(Protocol):
    async def incr(self, name: str) -> int: ...
    async def ttl(self, name: str) -> int: ...
    async def expire(self, name: str, time: int) -> bool: ...


class RedisRateLimiter:
    def __init__(self, redis: _RedisLike):
        self._redis = redis

    async def check(self, key: str, limit: int, window_seconds: int) -> RateLimitResult:
        try:
            count = await self._redis.incr(key)
            ttl = await self._redis.ttl(key)
            if ttl < 0:
                ttl = window_seconds
                await self._redis.expire(key, window_seconds)
            if count <= limit:
                return RateLimitResult(allowed=True)
            else:
                return RateLimitResult(allowed=False, retry_after=ttl)
        except RedisError as e:
            logger.warning("rate_limiter.redis_error", extra={"key": key, "error": str(e)})
            return RateLimitResult(allowed=True)
