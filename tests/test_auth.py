async def test_register_success(client):
    response = await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "testpass123"}
    )

    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["email"] == "user@test.com"


async def test_register_duplicate_email(client):
    response_1 = await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "testpass123"}
    )
    assert response_1.status_code == 201

    response_2 = await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "testpass1235"}
    )

    assert response_2.status_code == 409
    data = response_2.json()
    assert "detail" in data
