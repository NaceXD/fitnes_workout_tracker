from datetime import UTC, datetime

from redis.exceptions import RedisError

from app.infrastructure.adapters import RedisBruteForceProtector


async def test_is_blocked_initial_false(fake_redis):
    protector = RedisBruteForceProtector(redis=fake_redis)
    result = await protector.is_blocked("user@test.com")
    assert result.blocked is False


async def test_register_failure_below_threshold(fake_redis):
    protector = RedisBruteForceProtector(redis=fake_redis)
    key = "user@test.com"
    assert await protector.register_failure(key=key, block_after=10, block_seconds=900) is False
    assert await protector.register_failure(key=key, block_after=10, block_seconds=900) is False
    assert await protector.register_failure(key=key, block_after=10, block_seconds=900) is False
    result = await protector.is_blocked(key=key)
    assert result.blocked is False


async def test_register_failure_reaches_threshold(fake_redis):
    protector = RedisBruteForceProtector(redis=fake_redis)
    key = "user@test.com"
    for _ in range(9):
        assert await protector.register_failure(key=key, block_after=10, block_seconds=900) is False
    assert await protector.register_failure(key=key, block_after=10, block_seconds=900) is True
    result = await protector.is_blocked(key=key)
    assert result.blocked is True


async def test_is_blocked_after_block(fake_redis):
    protector = RedisBruteForceProtector(redis=fake_redis)
    key = "user@test.com"
    for _ in range(10):
        await protector.register_failure(key=key, block_after=10, block_seconds=900)

    assert await fake_redis.exists(f"login:blocked:{key}") == 1
    assert await fake_redis.exists(f"login:attempts:{key}") == 0
    assert await fake_redis.ttl(f"login:blocked:{key}") > 0


async def test_reset_clears_block(fake_redis):
    protector = RedisBruteForceProtector(redis=fake_redis)
    key = "user@test.com"
    for _ in range(10):
        await protector.register_failure(key, block_after=10, block_seconds=900)
    assert (await protector.is_blocked(key)).blocked is True

    await protector.reset(key)

    assert (await protector.is_blocked(key)).blocked is False

    assert await protector.register_failure(key, block_after=10, block_seconds=900) is False


async def test_is_blocked_returns_blocked_until(fake_redis):
    protector = RedisBruteForceProtector(redis=fake_redis)
    key = "user@test.com"
    for _ in range(10):
        await protector.register_failure(key=key, block_after=10, block_seconds=900)

    result = await protector.is_blocked(key)
    assert result.blocked is True
    assert result.blocked_until is not None
    diff = (result.blocked_until - datetime.now(UTC)).total_seconds()
    assert 800 < diff <= 900


class BrokenRedis:
    async def incr(self, name: str) -> int:
        raise RedisError("simulated")

    async def ttl(self, name: str) -> int:
        raise RedisError("simulated")

    async def expire(self, name: str, time: int) -> bool:
        raise RedisError("simulated")

    async def exists(self, name: str) -> int:
        raise RedisError("simulated")

    async def set(self, name: str, value: str, ex: int | None = None) -> bool:
        raise RedisError("simulated")

    async def delete(self, name: str) -> int:
        raise RedisError("simulated")


async def test_fail_closed_on_redis_error():
    protector = RedisBruteForceProtector(redis=BrokenRedis())
    assert (await protector.is_blocked("k")).blocked is True
