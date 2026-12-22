import logging
from datetime import UTC, datetime, timedelta
from typing import Protocol

from redis.exceptions import RedisError

from app.domain.ports import BlockStatus

logger = logging.getLogger(__name__)


class _RedisLike(Protocol):
    async def incr(self, name: str) -> int: ...
    async def ttl(self, name: str) -> int: ...
    async def expire(self, name: str, time: int) -> bool: ...
    async def exists(self, name: str) -> int: ...
    async def set(self, name: str, value: str, ex: int | None = None) -> bool: ...
    async def delete(self, name: str) -> int: ...


class RedisBruteForceProtector:
    def __init__(self, redis: _RedisLike):
        self._redis = redis

    async def is_blocked(self, key: str) -> BlockStatus:
        blocked_key = f"login:blocked:{key}"

        try:
            ttl = await self._redis.ttl(blocked_key)
        except RedisError as e:
            logger.warning("brute_force.redis_error", extra={"key": key, "error": str(e)})
            return BlockStatus(blocked=True)

        if ttl == -2:
            return BlockStatus(blocked=False, blocked_until=None)

        if ttl == -1:
            return BlockStatus(blocked=True)

        blocked_until = datetime.now(UTC) + timedelta(seconds=ttl)
        return BlockStatus(blocked=True, blocked_until=blocked_until)

    async def register_failure(self, key: str, block_after: int, block_seconds: int) -> bool:
        attempts_key = f"login:attempts:{key}"
        try:
            count = await self._redis.incr(attempts_key)
            ttl = await self._redis.ttl(attempts_key)
            if ttl < 0:
                await self._redis.expire(attempts_key, block_seconds)
            if count >= block_after:
                await self._redis.set(f"login:blocked:{key}", "1", ex=block_seconds)
                await self._redis.delete(attempts_key)
                return True
            return False

        except RedisError as e:
            logger.warning("brute_force.redis_error", extra={"key": key, "error": str(e)})
            return False

    async def reset(self, key: str) -> None:
        try:
            await self._redis.delete(f"login:attempts:{key}")
            await self._redis.delete(f"login:blocked:{key}")
        except RedisError as e:
            logger.warning("brute_force.redis_error", extra={"key": key, "error": str(e)})
