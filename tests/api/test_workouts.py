from uuid import uuid4


async def test_create_workout_success(client, auth_token, test_exercise_id):
    response = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert "sets" in data
    assert len(data["sets"]) == 1
    assert data["sets"][0]["sets"] == 3
    assert data["sets"][0]["reps"] == 10
    assert data["sets"][0]["weight"] == 50.0
    assert data["sets"][0]["position"] == 0


async def test_get_workouts_list(client, auth_token, test_exercise_id):
    create_response = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert create_response.status_code == 201

    created_id = create_response.json()["id"]

    response = await client.get(url="/workouts/", headers={"Authorization": f"Bearer {auth_token}"})
    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["id"] == created_id
    assert data[0]["title"] == "Грудь"
    assert len(data[0]["sets"]) == 1


async def test_get_workout_not_found(client, auth_token, test_exercise_id):
    create_response = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert create_response.status_code == 201

    response = await client.get(
        url="/workouts/bc942ddb-e501-48b1-88f8-0dbd6a4413d4",
        headers={"Authorization": f"Bearer {auth_token}"},
    )

    assert response.status_code == 404


async def test_get_foreign_workout_returns_404(
    client, auth_token, test_exercise_id, second_user_token
):
    create_response = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert create_response.status_code == 201

    created_id = create_response.json()["id"]

    response = await client.get(
        url=f"/workouts/{created_id}", headers={"Authorization": f"Bearer {second_user_token}"}
    )

    assert response.status_code == 404


async def test_get_workout_success(client, auth_token, test_exercise_id):
    create_response = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert create_response.status_code == 201
    created_id = create_response.json()["id"]
    response = await client.get(
        url=f"/workouts/{created_id}", headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "sets" in data
    assert len(data["sets"]) == 1
    assert data["sets"][0]["sets"] == 3
    assert data["sets"][0]["reps"] == 10
    assert data["sets"][0]["weight"] == 50.0
    assert data["id"] == created_id
    assert data["title"] == "Грудь"
    assert data["notes"] == "Тест тренировка"
    assert data["sets"][0]["position"] == 0


async def test_get_workout_with_multiple_sets(client, auth_token, test_exercise_id):
    exercise = await client.post(
        url="/exercises/", json={"name": "Приседание", "muscle_group": "Ноги"}
    )
    assert exercise.status_code == 201
    exercise_id = exercise.json()["id"]
    workout = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [
                {"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0},
                {"exercise_id": str(exercise_id), "sets": 2, "reps": 15, "weight": 60.0},
            ],
        },
    )
    assert workout.status_code == 201
    workout_id = workout.json()["id"]
    response = await client.get(
        url=f"/workouts/{workout_id}", headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()

    assert len(data["sets"]) == 2
    assert data["sets"][0]["exercise_id"] == str(test_exercise_id)
    assert data["sets"][0]["position"] == 0
    assert data["sets"][1]["exercise_id"] == str(exercise_id)
    assert data["sets"][1]["position"] == 1


async def test_get_workout_sets_order(client, auth_token, test_exercise_id):
    ex2 = await client.post(
        url="/exercises/",
        json={"name": "Приседание", "muscle_group": "Ноги"},
    )
    assert ex2.status_code == 201
    ex2_id = ex2.json()["id"]

    ex3 = await client.post(
        url="/exercises/",
        json={"name": "Становая тяга", "muscle_group": "Спина"},
    )
    assert ex3.status_code == 201
    ex3_id = ex3.json()["id"]

    create_response = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Полная тренировка",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Три упражнения по порядку",
            "sets": [
                {"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0},
                {"exercise_id": ex2_id, "sets": 4, "reps": 8, "weight": 70.0},
                {"exercise_id": ex3_id, "sets": 3, "reps": 5, "weight": 100.0},
            ],
        },
    )
    assert create_response.status_code == 201
    workout_id = create_response.json()["id"]

    response = await client.get(
        url=f"/workouts/{workout_id}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()

    assert len(data["sets"]) == 3
    assert [s["exercise_id"] for s in data["sets"]] == [
        str(test_exercise_id),
        ex2_id,
        ex3_id,
    ]
    assert [s["position"] for s in data["sets"]] == [0, 1, 2]


async def test_update_workout_success(client, auth_token, test_exercise_id):
    created = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Тест тренировка",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Заметка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 1, "reps": 1, "weight": 50.0}],
        },
    )
    assert created.status_code == 201
    created_id = created.json()["id"]
    old_set_ids = {s["id"] for s in created.json()["sets"]}

    ex2 = await client.post(
        url="/exercises/",
        json={"name": "Приседание", "muscle_group": "Ноги"},
    )
    assert ex2.status_code == 201
    ex2_id = ex2.json()["id"]

    response = await client.put(
        url=f"/workouts/{created_id}",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Тест тренировка обновленная",
            "performed_at": "2026-12-15T10:00:00Z",
            "notes": "Заметка обновленная",
            "sets": [
                {"exercise_id": str(test_exercise_id), "sets": 2, "reps": 10, "weight": 50.0},
                {"exercise_id": str(ex2_id), "sets": 5, "reps": 15, "weight": 60.0},
            ],
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Тест тренировка обновленная"
    assert data["notes"] == "Заметка обновленная"
    assert len(data["sets"]) == 2
    assert [s["position"] for s in data["sets"]] == [0, 1]
    assert old_set_ids.isdisjoint({s["id"] for s in data["sets"]})


async def test_update_workout_not_found(client, auth_token, test_exercise_id):
    response = await client.put(
        url=f"/workouts/{uuid4()}",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Тест тренировка",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Заметка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 1, "reps": 1, "weight": 50.0}],
        },
    )
    assert response.status_code == 404


async def test_update_foreign_workout_returns_404(
    client, auth_token, second_user_token, test_exercise_id
):
    created = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Тест тренировка",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Заметка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 1, "reps": 1, "weight": 50.0}],
        },
    )
    assert created.status_code == 201
    created_id = created.json()["id"]
    response = await client.put(
        url=f"/workouts/{created_id}",
        headers={"Authorization": f"Bearer {second_user_token}"},
        json={
            "title": "Новое название",
            "performed_at": "2026-12-15T10:00:00Z",
            "notes": "Новая заметка",
            "sets": [
                {"exercise_id": str(test_exercise_id), "sets": 11, "reps": 15, "weight": 60.0}
            ],
        },
    )
    assert response.status_code == 404


async def test_delete_workout_success(client, auth_token, test_exercise_id):
    created = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Тест тренировка",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Заметка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 1, "reps": 1, "weight": 50.0}],
        },
    )
    assert created.status_code == 201
    created_id = created.json()["id"]

    delete_response = await client.delete(
        url=f"/workouts/{created_id}", headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert delete_response.status_code == 204
    get_response = await client.get(
        url=f"/workouts/{created_id}", headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert get_response.status_code == 404


async def test_delete_workout_not_found(client, auth_token):
    response = await client.delete(
        url=f"/workouts/{uuid4()}", headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 404


async def test_delete_foreign_workout_returns_404(
    client, auth_token, second_user_token, test_exercise_id
):
    created = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Тест тренировка",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Заметка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 1, "reps": 1, "weight": 50.0}],
        },
    )
    assert created.status_code == 201
    created_id = created.json()["id"]
    response = await client.delete(
        url=f"/workouts/{created_id}", headers={"Authorization": f"Bearer {second_user_token}"}
    )
    assert response.status_code == 404
