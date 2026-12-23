from app.infrastructure.adapters import RedisCache
from tests.fakes import BrokenRedis


async def test_get_returns_none_when_empty(fake_redis):
    cache = RedisCache(redis=fake_redis)

    assert await cache.get("missing") is None


async def test_set_and_get(fake_redis):
    cache = RedisCache(redis=fake_redis)
    await cache.set("k", "v", ttl=60)
    assert await cache.get("k") == "v"


async def test_set_with_ttl(fake_redis):
    cache = RedisCache(redis=fake_redis)
    await cache.set("k", "v", ttl=60)
    assert await fake_redis.ttl("k") > 0


async def test_delete_pattern_deletes_matching(fake_redis):
    cache = RedisCache(redis=fake_redis)
    await cache.set("cache:exercises:all", "v", ttl=60)
    await cache.set("cache:exercises:group:грудь", "v", ttl=60)
    await cache.set("cache:workouts:all", "v", ttl=60)
    assert await cache.delete_pattern("cache:exercises:*") == 2

    assert await cache.get("cache:exercises:all") is None
    assert await cache.get("cache:exercises:group:грудь") is None
    assert await cache.get("cache:workouts:all") == "v"


async def test_delete_pattern_returns_zero_when_no_matches(fake_redis):
    cache = RedisCache(redis=fake_redis)
    assert await cache.delete_pattern("nonexistent:*") == 0


async def test_get_fail_open_on_redis_error():
    cache = RedisCache(redis=BrokenRedis())
    assert await cache.get("k") is None


async def test_set_fail_open_on_redis_error():
    cache = RedisCache(redis=BrokenRedis())
    await cache.set("k", "v", ttl=60)


async def test_delete_pattern_fail_open_on_redis_error():
    cache = RedisCache(redis=BrokenRedis())
    assert await cache.delete_pattern("*") == 0
