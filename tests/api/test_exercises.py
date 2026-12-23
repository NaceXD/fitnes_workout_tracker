import asyncio
from uuid import uuid4


async def test_create_exercise(client):
    response = await client.post(
        url="/exercises/", json={"name": "Жим лежа", "muscle_group": "Грудь"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Жим лежа"
    assert data["muscle_group"] == "Грудь"
    assert "id" in data


async def test_create_exercise_duplicate(client):
    response_1 = await client.post(
        url="/exercises/", json={"name": "Жим лежа", "muscle_group": "Грудь"}
    )

    assert response_1.status_code == 201

    response_2 = await client.post(
        url="/exercises/", json={"name": "Жим лежа", "muscle_group": "Грудь"}
    )

    assert response_2.status_code == 201
    assert response_2.json()["id"] == response_1.json()["id"]


async def test_create_exercise_case_insensitive_duplicate(client):
    response_1 = await client.post(
        url="/exercises/",
        json={"name": "Жим лежа", "muscle_group": "Грудь", "description": "Упражнение на грудь"},
    )

    assert response_1.status_code == 201

    response_2 = await client.post(
        url="/exercises/", json={"name": "жим лежа", "muscle_group": "грудь"}
    )

    assert response_2.status_code == 201
    assert response_2.json()["id"] == response_1.json()["id"]
    assert response_2.json()["description"] == "Упражнение на грудь"


async def test_exercise_get_or_create_race_condition(client):
    results = await asyncio.gather(
        client.post(url="/exercises/", json={"name": "Race", "muscle_group": "Грудь"}),
        client.post(url="/exercises/", json={"name": "Race", "muscle_group": "Грудь"}),
    )
    assert all(r.status_code == 201 for r in results)
    assert results[0].json()["id"] == results[1].json()["id"]


async def test_get_all_exercise(client):
    await client.post(url="/exercises/", json={"name": "Жим лежа", "muscle_group": "Грудь"})

    await client.post(url="/exercises/", json={"name": "Приседание", "muscle_group": "Ноги"})

    response = await client.get(url="/exercises/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2


async def test_get_all_filtered_by_muscle_group(client):
    await client.post(url="/exercises/", json={"name": "Жим лежа", "muscle_group": "Грудь"})

    await client.post(url="/exercises/", json={"name": "Приседание", "muscle_group": "Ноги"})

    response_1 = await client.get(url="/exercises/?muscle_group=грудь")
    assert response_1.status_code == 200
    data = response_1.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["muscle_group"] == "Грудь"
    response_2 = await client.get(url="/exercises/?muscle_group=бицепс")
    assert response_2.status_code == 200
    data_2 = response_2.json()
    assert isinstance(data_2, list)
    assert len(data_2) == 0


async def test_get_exercise_by_id(client):
    response_create = await client.post(
        url="/exercises/",
        json={"name": "Жим лежа", "muscle_group": "Грудь", "description": "Упражнение на грудь"},
    )
    assert response_create.status_code == 201
    exercise_id = response_create.json()["id"]

    response = await client.get(url=f"/exercises/{exercise_id}")
    assert response.status_code == 200
    data = response.json()

    assert data["id"] == exercise_id
    assert data["name"] == "Жим лежа"
    assert data["muscle_group"] == "Грудь"
    assert data["description"] == "Упражнение на грудь"


async def test_get_exercise_not_found(client):
    response = await client.get(url=f"/exercises/{uuid4()}")
    assert response.status_code == 404


async def test_exercises_cache_populated_after_get(client, fake_redis):

    await client.post(url="/exercises/", json={"name": "Присед", "muscle_group": "Ноги"})

    response = await client.get(url="/exercises/")
    assert response.status_code == 200

    assert await fake_redis.exists("cache:exercises:all") == 1


async def test_exercises_cache_invalidated_on_create(client, fake_redis):

    await client.get(url="/exercises/")
    assert await fake_redis.exists("cache:exercises:all") == 1

    await client.post(url="/exercises/", json={"name": "Планка", "muscle_group": "Пресс"})
    assert await fake_redis.exists("cache:exercises:all") == 0
