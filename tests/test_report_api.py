from datetime import date
from uuid import uuid4


async def test_summary_success(client, auth_token, test_exercise_id):
    workout_1 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert workout_1.status_code == 201
    workout_2 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-15T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert workout_2.status_code == 201
    from_date = date(2026, 12, 14)
    to_date = date(2026, 12, 15)
    response = await client.get(
        url=f"/reports/summary?from_date={from_date}&to_date={to_date}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    total_volume = (50.0 * 3 * 10) * 2
    total_reps = (3 * 10) * 2
    assert data["workouts_count"] == 2
    assert data["total_volume"] == total_volume
    assert data["total_sets"] == 6
    assert data["total_reps"] == total_reps


async def test_summary_empty_period(client, auth_token, test_exercise_id):
    from_date = date(2027, 1, 1)
    to_date = date(2027, 1, 2)
    workout_1 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert workout_1.status_code == 201
    workout_2 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-15T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert workout_2.status_code == 201

    response = await client.get(
        url=f"/reports/summary?from_date={from_date}&to_date={to_date}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["workouts_count"] == 0
    assert data["total_volume"] == 0.0
    assert data["total_sets"] == 0
    assert data["total_reps"] == 0


async def test_summary_distinct_count(client, auth_token, test_exercise_id):
    ex2 = await client.post(
        url="/exercises/",
        json={"name": "Приседание", "muscle_group": "Ноги"},
    )
    assert ex2.status_code == 201
    ex2_id = ex2.json()["id"]
    workout = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [
                {"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0},
                {"exercise_id": str(ex2_id), "sets": 10, "reps": 15, "weight": 60.0},
            ],
        },
    )

    assert workout.status_code == 201
    from_date = date(2026, 12, 14)
    to_date = date(2026, 12, 15)
    response = await client.get(
        url=f"/reports/summary?from_date={from_date}&to_date={to_date}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    total_volume = (50.0 * 3 * 10) + (60.0 * 10 * 15)
    total_reps = (3 * 10) + (10 * 15)
    assert data["workouts_count"] == 1
    assert data["total_sets"] == 13
    assert data["total_reps"] == total_reps
    assert data["total_volume"] == total_volume


async def test_summary_invalid_range(client, auth_token):
    from_date = date(2026, 12, 11)
    to_date = date(2026, 11, 12)

    response = await client.get(
        url=f"/reports/summary?from_date={from_date}&to_date={to_date}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 422


async def test_summary_foreign_user(client, auth_token, test_exercise_id, second_user_token):
    workout = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-14T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert workout.status_code == 201

    from_date = date(2026, 12, 14)
    to_date = date(2026, 12, 15)
    response = await client.get(
        url=f"/reports/summary?from_date={from_date}&to_date={to_date}",
        headers={"Authorization": f"Bearer {second_user_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["workouts_count"] == 0
    assert data["total_sets"] == 0
    assert data["total_reps"] == 0
    assert data["total_volume"] == 0.0


async def test_summary_date_boundary(client, auth_token, test_exercise_id):
    workout_1 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-31T18:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert workout_1.status_code == 201
    from_date = date(2026, 12, 31)
    to_date = date(2026, 12, 31)
    response_1 = await client.get(
        url=f"/reports/summary?from_date={from_date}&to_date={to_date}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response_1.status_code == 200
    assert response_1.json()["workouts_count"] == 1
    workout1_id = workout_1.json()["id"]

    await client.delete(
        url=f"/workouts/{workout1_id}", headers={"Authorization": f"Bearer {auth_token}"}
    )
    workout_2 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2027-01-01T00:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 5, "reps": 10, "weight": 50.0}],
        },
    )
    assert workout_2.status_code == 201
    response_2 = await client.get(
        url=f"/reports/summary?from_date={from_date}&to_date={to_date}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response_2.status_code == 200
    assert response_2.json()["workouts_count"] == 0


async def test_records_success(client, auth_token, test_exercise_id):
    workout_1 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-12T18:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert workout_1.status_code == 201
    workout_2 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-15T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 70.0}],
        },
    )
    assert workout_2.status_code == 201

    response = await client.get(
        url="/reports/records", headers={"Authorization": f"Bearer {auth_token}"}
    )

    assert response.status_code == 200
    records = response.json()
    assert records[0]["max_weight"] == 70.0
    assert records[0]["achieved_at"].startswith("2026-12-15")


async def test_records_multiple_exercises(client, auth_token, test_exercise_id):
    ex2 = await client.post(
        url="/exercises/",
        json={"name": "Приседание", "muscle_group": "Ноги"},
    )
    assert ex2.status_code == 201
    ex2_id = ex2.json()["id"]

    workout = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-15T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [
                {"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 70.0},
                {"exercise_id": str(ex2_id), "sets": 5, "reps": 10, "weight": 65.0},
            ],
        },
    )
    assert workout.status_code == 201

    response = await client.get(
        url="/reports/records", headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    records = response.json()

    assert len(records) == 2
    by_name = {r["exercise_name"]: r for r in records}
    assert by_name["Жим лежа"]["max_weight"] == 70.0
    assert by_name["Приседание"]["max_weight"] == 65.0


async def test_progress_success(client, auth_token, test_exercise_id):
    workout_1 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-12T18:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 50.0}],
        },
    )
    assert workout_1.status_code == 201
    workout_2 = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-13T18:00:00Z",
            "notes": "Тест тренировка",
            "sets": [{"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 60.0}],
        },
    )
    assert workout_2.status_code == 201

    response = await client.get(
        url=f"/reports/progress/{test_exercise_id}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    progress = response.json()

    assert len(progress["points"]) == 2
    assert progress["points"][0]["max_weight"] == 50.0
    assert progress["points"][1]["max_weight"] == 60.0
    assert progress["points"][0]["performed_at"].startswith("2026-12-12")
    assert progress["points"][1]["performed_at"].startswith("2026-12-13")
    assert progress["exercise_name"] == "Жим лежа"
    assert progress["exercise_id"] == str(test_exercise_id)


async def test_progress_exercise_not_found(client, auth_token):
    response = await client.get(
        url=f"/reports/progress/{uuid4()}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 404


async def test_progress_no_workouts(client, auth_token, test_exercise_id):
    response = await client.get(
        url=f"/reports/progress/{test_exercise_id}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    progress = response.json()
    assert progress["points"] == []


async def test_top_exercises_success(client, auth_token):
    ex1 = await client.post(
        url="/exercises/",
        json={"name": "Присед", "muscle_group": "Ноги"},
    )
    assert ex1.status_code == 201
    ex1_id = ex1.json()["id"]
    ex2 = await client.post(
        url="/exercises/",
        json={"name": "Жим", "muscle_group": "Грудь"},
    )
    assert ex2.status_code == 201
    ex2_id = ex2.json()["id"]

    workout = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Тест тренировка",
            "performed_at": "2026-12-12T18:00:00Z",
            "notes": "Тест тренировка",
            "sets": [
                {"exercise_id": str(ex2_id), "sets": 3, "reps": 10, "weight": 50.0},
                {"exercise_id": str(ex1_id), "sets": 5, "reps": 10, "weight": 60.0},
            ],
        },
    )
    assert workout.status_code == 201

    response = await client.get(
        url="/reports/top-exercises", headers={"Authorization": f"Bearer {auth_token}"}
    )

    assert response.status_code == 200
    top_exercises = response.json()
    assert len(top_exercises) == 2
    assert top_exercises[0]["exercise_name"] == "Присед"
    assert top_exercises[0]["total_volume"] == 3000.0
    assert top_exercises[0]["total_sets"] == 5
    assert top_exercises[0]["usage_count"] == 1
    assert top_exercises[1]["exercise_name"] == "Жим"
    assert top_exercises[1]["total_volume"] == 1500.0
    assert top_exercises[1]["total_sets"] == 3
    assert top_exercises[1]["usage_count"] == 1


async def test_top_exercises_limit(client, auth_token, test_exercise_id):
    ex1 = await client.post(
        url="/exercises/",
        json={"name": "Присед", "muscle_group": "Ноги"},
    )
    assert ex1.status_code == 201
    ex1_id = ex1.json()["id"]
    ex2 = await client.post(
        url="/exercises/",
        json={"name": "Пресс", "muscle_group": "Живот"},
    )
    assert ex2.status_code == 201
    ex2_id = ex2.json()["id"]

    workout = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Тест тренировка",
            "performed_at": "2026-12-12T18:00:00Z",
            "notes": "Тест тренировка",
            "sets": [
                {"exercise_id": str(ex2_id), "sets": 3, "reps": 10, "weight": 50.0},
                {"exercise_id": str(ex1_id), "sets": 5, "reps": 10, "weight": 60.0},
                {"exercise_id": str(test_exercise_id), "sets": 1, "reps": 2, "weight": 40.0},
            ],
        },
    )
    assert workout.status_code == 201

    response = await client.get(
        url="/reports/top-exercises?limit=2", headers={"Authorization": f"Bearer {auth_token}"}
    )

    assert response.status_code == 200
    top_exercises = response.json()
    assert len(top_exercises) == 2
    assert top_exercises[0]["exercise_name"] == "Присед"
    assert top_exercises[0]["total_volume"] == 3000.0
    assert top_exercises[0]["total_sets"] == 5
    assert top_exercises[0]["usage_count"] == 1
    assert top_exercises[1]["exercise_name"] == "Пресс"
    assert top_exercises[1]["total_volume"] == 1500.0
    assert top_exercises[1]["total_sets"] == 3
    assert top_exercises[1]["usage_count"] == 1


async def test_top_exercises_foreign_user(client, auth_token, test_exercise_id, second_user_token):
    workout = await client.post(
        url="/workouts/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "title": "Грудь",
            "performed_at": "2026-12-15T10:00:00Z",
            "notes": "Тест тренировка",
            "sets": [
                {"exercise_id": str(test_exercise_id), "sets": 3, "reps": 10, "weight": 70.0},
            ],
        },
    )
    assert workout.status_code == 201

    response = await client.get(
        url="/reports/top-exercises", headers={"Authorization": f"Bearer {second_user_token}"}
    )
    assert response.status_code == 200
    top_exercises = response.json()
    assert top_exercises == []
