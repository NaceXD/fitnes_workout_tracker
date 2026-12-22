import asyncio

import pytest


async def test_register_success(client):
    response = await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP@ss123"}
    )

    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["email"] == "user@test.com"


async def test_register_duplicate_email(client):
    response_1 = await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP@ss123"}
    )
    assert response_1.status_code == 201

    response_2 = await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP@ss1235"}
    )

    assert response_2.status_code == 409
    data = response_2.json()
    assert "detail" in data


async def test_register_invalid_email(client):
    response = await client.post(
        url="/auth/register", json={"email": "not-an-email", "password": "TestP@ss123"}
    )
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


async def test_register_race_condition(client):
    results = await asyncio.gather(
        client.post(
            url="/auth/register",
            json={"email": "race@test.com", "password": "TestP@ss123"},
        ),
        client.post(
            url="/auth/register",
            json={"email": "race@test.com", "password": "TestP@ss123"},
        ),
    )

    statuses = sorted(r.status_code for r in results)
    assert statuses == [201, 409]


@pytest.mark.parametrize(
    "password, expected_status",
    [
        ("testp@ss123", 422),
        ("TESTP@SS123", 422),
        ("TestP@ssword", 422),
        ("TestPass123", 422),
        ("TestP@ss123", 201),
    ],
)
async def test_weak_password(client, password, expected_status):
    response = await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": password}
    )

    assert response.status_code == expected_status
    data = response.json()
    if response.status_code != 201:
        assert "detail" in data
    else:
        assert "id" in data


@pytest.mark.parametrize(
    "password, expected_status",
    [("P@ss123", 422), ("P@s1" * 32 + "s", 422), ("TestP@s1", 201), ("P@s1" * 32, 201)],
)
async def test_register_password_length(client, password, expected_status):
    response = await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": password}
    )

    assert response.status_code == expected_status
    data = response.json()
    if response.status_code != 201:
        assert "detail" in data
    else:
        assert "id" in data


async def test_register_disallowed_special_char(client):
    response = await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP€ss123"}
    )

    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


async def test_login_success(client):
    await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP@ss123"}
    )
    response = await client.post(
        url="/auth/login", data={"username": "user@test.com", "password": "TestP@ss123"}
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


async def test_login_invalid_credentials(client):
    await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP@ss123"}
    )

    response_1 = await client.post(
        url="/auth/login", data={"username": "test@user.com", "password": "TestP@ss123"}
    )
    response_2 = await client.post(
        url="/auth/login", data={"username": "user@test.com", "password": "TestP@s123"}
    )

    assert response_1.status_code == 401
    assert response_2.status_code == 401


async def test_get_me_success(client):
    await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP@ss12"}
    )
    response = await client.post(
        url="/auth/login", data={"username": "user@test.com", "password": "TestP@ss12"}
    )
    assert response.status_code == 200

    data = response.json()
    token = data["access_token"]
    me_response = await client.get(url="/users/me", headers={"Authorization": f"Bearer {token}"})

    assert me_response.status_code == 200
    assert me_response.json()["email"] == "user@test.com"


async def test_get_me_unauthorized(client):
    response = await client.get(
        url="/users/me",
    )
    assert response.status_code == 401


async def test_login_rate_limit_exceeded(client):
    await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP@ss123"}
    )
    for _ in range(10):
        r = await client.post(
            url="/auth/login",
            data={"username": "user@test.com", "password": "WrongP@ss123"},
        )
        assert r.status_code == 401
    r = await client.post(
        url="/auth/login",
        data={"username": "user@test.com", "password": "WrongP@ss123"},
    )
    assert r.status_code == 429
    assert "Retry-After" in r.headers


async def test_login_brute_force_blocked(client, fake_redis):
    await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP@ss123"}
    )

    for _ in range(10):
        r = await client.post(
            url="/auth/login",
            data={"username": "user@test.com", "password": "WrongP@ss123"},
        )
        assert r.status_code == 401

    await fake_redis.delete("login:email:user@test.com")

    r = await client.post(
        url="/auth/login",
        data={"username": "user@test.com", "password": "WrongP@ss123"},
    )
    assert r.status_code == 423
