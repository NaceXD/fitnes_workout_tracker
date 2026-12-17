from datetime import UTC, datetime
from uuid import uuid4

import pytest

from app.application.services import WorkoutService
from app.exceptions import WorkoutNotFoundError


async def test_create_workout_success(fake_workout_repo):
    service = WorkoutService(repo=fake_workout_repo)
    user_id = uuid4()
    exercise_id = uuid4()

    sets_data = [{"exercise_id": exercise_id, "sets": 3, "reps": 10, "weight": 50.0}]

    workout = await service.create_workout(
        user_id=user_id,
        title="Грудь",
        performed_at=datetime.now(UTC),
        sets_data=sets_data,
        notes="Заметка",
    )

    assert workout.title == "Грудь"
    assert workout.notes == "Заметка"
    assert workout.user_id == user_id
    assert workout.id in fake_workout_repo.workouts
    assert len(fake_workout_repo.sets[workout.id]) == 1

    saved_set = fake_workout_repo.sets[workout.id][0]

    assert saved_set.sets == 3
    assert saved_set.reps == 10
    assert saved_set.weight == 50.0
    assert saved_set.exercise_id == exercise_id
    assert saved_set.workout_id == workout.id
    assert saved_set.position == 0


async def test_get_user_workouts_returns_only_own(fake_workout_repo):
    service = WorkoutService(repo=fake_workout_repo)
    user_1 = uuid4()
    user_2 = uuid4()
    exercise_id = uuid4()
    sets_data = [{"exercise_id": exercise_id, "sets": 3, "reps": 10, "weight": 50.0}]

    workout_1 = await service.create_workout(
        user_id=user_1,
        title="Грудь",
        performed_at=datetime.now(UTC),
        sets_data=sets_data,
        notes="Заметка",
    )
    await service.create_workout(
        user_id=user_2,
        title="Грудь",
        performed_at=datetime.now(UTC),
        sets_data=sets_data,
        notes="Заметка",
    )
    result = await service.get_user_workouts(user_id=user_1)
    assert len(result) == 1
    assert result[0].user_id == user_1
    assert result[0].id == workout_1.id


async def test_get_workout_success(fake_workout_repo):
    service = WorkoutService(repo=fake_workout_repo)
    user_id = uuid4()
    exercise_id = uuid4()
    sets_data = [{"exercise_id": exercise_id, "sets": 3, "reps": 10, "weight": 50.0}]

    workout = await service.create_workout(
        user_id=user_id,
        title="Грудь",
        performed_at=datetime.now(UTC),
        sets_data=sets_data,
        notes="Заметка",
    )
    found = await service.get_workout(workout_id=workout.id, user_id=user_id)

    assert found.id == workout.id


async def test_get_workout_not_found(fake_workout_repo):
    service = WorkoutService(repo=fake_workout_repo)

    with pytest.raises(WorkoutNotFoundError):
        await service.get_workout(workout_id=uuid4(), user_id=uuid4())


async def test_get_foreign_workout_returns_not_found(fake_workout_repo):
    service = WorkoutService(repo=fake_workout_repo)
    user_1 = uuid4()
    user_2 = uuid4()
    exercise_id = uuid4()
    sets_data = [{"exercise_id": exercise_id, "sets": 3, "reps": 10, "weight": 50.0}]

    workout = await service.create_workout(
        user_id=user_1,
        title="Грудь",
        performed_at=datetime.now(UTC),
        sets_data=sets_data,
        notes="Заметка",
    )
    with pytest.raises(WorkoutNotFoundError):
        await service.get_workout(workout_id=workout.id, user_id=user_2)
