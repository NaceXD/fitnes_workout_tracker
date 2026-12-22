import logging

from redis.exceptions import RedisError

from app.domain.ports import RateLimitResult
from app.infrastructure.protocols import RedisLike

logger = logging.getLogger(__name__)


class RedisRateLimiter:
    def __init__(self, redis: RedisLike):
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
