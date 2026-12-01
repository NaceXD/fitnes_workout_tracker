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
