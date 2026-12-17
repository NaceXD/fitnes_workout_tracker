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
    exercise_ids = {s["exercise_id"] for s in data["sets"]}
    assert exercise_ids == {str(test_exercise_id), str(exercise_id)}
