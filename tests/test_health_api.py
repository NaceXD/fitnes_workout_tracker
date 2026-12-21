async def test_health_ok(client):
    response = await client.get(url="/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_health_redis_ok(client):
    response = await client.get(url="/health/redis")
    assert response.status_code == 200
    assert response.json() == {"redis": "ok"}
