from uuid import uuid4

import pytest

from app.application.services import ExerciseService
from app.exceptions import ExerciseNotFoundError


async def test_get_or_create_new(fake_exercise_repo):
    service = ExerciseService(repo=fake_exercise_repo)

    exercise = await service.get_or_create(
        name="Жим лежа", muscle_group="Грудь", description="Упражнение на грудь"
    )

    assert exercise.name == "Жим лежа"
    assert exercise.muscle_group == "Грудь"
    assert exercise.id in fake_exercise_repo.exercises


async def test_get_or_create_existing(fake_exercise_repo):
    service = ExerciseService(repo=fake_exercise_repo)

    exercise_1 = await service.get_or_create(
        name="Жим лежа", muscle_group="Грудь", description="Упражнение на грудь"
    )

    assert exercise_1.id in fake_exercise_repo.exercises

    exercise_2 = await service.get_or_create(name="Жим лежа", muscle_group="Грудь")

    assert len(fake_exercise_repo.exercises) == 1
    assert exercise_1.id == exercise_2.id
    assert exercise_2.id in fake_exercise_repo.exercises
    assert exercise_2.description == "Упражнение на грудь"


async def test_get_or_create_case_insensitive(fake_exercise_repo):
    service = ExerciseService(repo=fake_exercise_repo)

    exercise_1 = await service.get_or_create(
        name="Жим лежа", muscle_group="Грудь", description="Упражнение на грудь"
    )

    assert exercise_1.id in fake_exercise_repo.exercises

    exercise_2 = await service.get_or_create(name="жим лежа", muscle_group="грудь")

    assert exercise_2.id in fake_exercise_repo.exercises
    assert exercise_2.id == exercise_1.id
    assert len(fake_exercise_repo.exercises) == 1


async def test_get_all_filtered(fake_exercise_repo):
    service = ExerciseService(repo=fake_exercise_repo)
    await service.get_or_create(
        name="Жим лежа", muscle_group="Грудь", description="Упражнение на грудь"
    )
    await service.get_or_create(name="Приседание", muscle_group="Ноги")
    assert len(fake_exercise_repo.exercises) == 2
    result = await service.get_all(muscle_group="грудь")
    assert len(result) == 1
    assert result[0].name == "Жим лежа"


async def test_get_by_id_not_found(fake_exercise_repo):
    service = ExerciseService(repo=fake_exercise_repo)
    with pytest.raises(ExerciseNotFoundError):
        await service.get_by_id(exercise_id=uuid4())
