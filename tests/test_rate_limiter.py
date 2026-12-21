from redis.exceptions import RedisError

from app.infrastructure.adapters import RedisRateLimiter


async def test_check_allows_within_limit(fake_redis):
    limiter = RedisRateLimiter(redis=fake_redis)
    assert await limiter.check("key", limit=3, window_seconds=60) is True
    assert await limiter.check("key", limit=3, window_seconds=60) is True
    assert await limiter.check("key", limit=3, window_seconds=60) is True


async def test_check_blocks_after_limit(fake_redis):
    limiter = RedisRateLimiter(redis=fake_redis)
    await limiter.check("key", limit=3, window_seconds=60)
    await limiter.check("key", limit=3, window_seconds=60)
    await limiter.check("key", limit=3, window_seconds=60)
    assert await limiter.check("key", limit=3, window_seconds=60) is False
    assert await limiter.check("key", limit=3, window_seconds=60) is False


async def test_check_sets_ttl(fake_redis):
    limiter = RedisRateLimiter(redis=fake_redis)
    await limiter.check("key", limit=3, window_seconds=60)
    ttl = await fake_redis.ttl("key")
    assert ttl > 0


async def test_check_different_keys_independent(fake_redis):
    limiter = RedisRateLimiter(redis=fake_redis)
    await limiter.check("key1", limit=1, window_seconds=60)
    assert await limiter.check("key1", limit=1, window_seconds=60) is False

    assert await limiter.check("key2", limit=1, window_seconds=60) is True


class BrokenRedis:
    async def incr(self, name: str) -> int:
        raise RedisError("simulated")

    async def ttl(self, name: str) -> int:
        raise RedisError("simulated")

    async def expire(self, name: str, time: int) -> bool:
        raise RedisError("simulated")


async def test_check_fail_open_on_redis_error():
    limiter = RedisRateLimiter(redis=BrokenRedis())
    assert await limiter.check("k", limit=3, window_seconds=60) is True
