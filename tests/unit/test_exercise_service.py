from uuid import uuid4

import pytest

from app.application.services import ExerciseService
from app.exceptions import ExerciseNotFoundError


async def test_get_or_create_new(fake_exercise_repo, fake_cache):
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)

    exercise = await service.get_or_create(
        name="Жим лежа", muscle_group="Грудь", description="Упражнение на грудь"
    )

    assert exercise.name == "Жим лежа"
    assert exercise.muscle_group == "Грудь"
    assert exercise.id in fake_exercise_repo.exercises


async def test_get_or_create_existing(fake_exercise_repo, fake_cache):
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)

    exercise_1 = await service.get_or_create(
        name="Жим лежа", muscle_group="Грудь", description="Упражнение на грудь"
    )

    assert exercise_1.id in fake_exercise_repo.exercises

    exercise_2 = await service.get_or_create(name="Жим лежа", muscle_group="Грудь")

    assert len(fake_exercise_repo.exercises) == 1
    assert exercise_1.id == exercise_2.id
    assert exercise_2.id in fake_exercise_repo.exercises
    assert exercise_2.description == "Упражнение на грудь"


async def test_get_or_create_case_insensitive(fake_exercise_repo, fake_cache):
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)

    exercise_1 = await service.get_or_create(
        name="Жим лежа", muscle_group="Грудь", description="Упражнение на грудь"
    )

    assert exercise_1.id in fake_exercise_repo.exercises

    exercise_2 = await service.get_or_create(name="жим лежа", muscle_group="грудь")

    assert exercise_2.id in fake_exercise_repo.exercises
    assert exercise_2.id == exercise_1.id
    assert len(fake_exercise_repo.exercises) == 1


async def test_get_all_filtered(fake_exercise_repo, fake_cache):
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)
    await service.get_or_create(
        name="Жим лежа", muscle_group="Грудь", description="Упражнение на грудь"
    )
    await service.get_or_create(name="Приседание", muscle_group="Ноги")
    assert len(fake_exercise_repo.exercises) == 2
    result = await service.get_all(muscle_group="грудь")
    assert len(result) == 1
    assert result[0].name == "Жим лежа"


async def test_get_by_id_not_found(fake_exercise_repo, fake_cache):
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)
    with pytest.raises(ExerciseNotFoundError):
        await service.get_by_id(exercise_id=uuid4())


async def test_get_all_caches_on_miss(fake_exercise_repo, fake_cache):
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)
    await service.get_all()
    assert fake_cache.set_calls
    key, _, ttl = fake_cache.set_calls[0]
    assert key == "cache:exercises:all"
    assert ttl == 300


async def test_get_all_returns_from_cache(fake_exercise_repo, fake_cache):
    import json
    from uuid import uuid4

    exercise_id = uuid4()
    fake_cache._data["cache:exercises:all"] = json.dumps(
        [{"id": str(exercise_id), "name": "Жим лежа", "muscle_group": "Грудь", "description": None}]
    )
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)
    result = await service.get_all()
    assert len(result) == 1
    assert result[0].id == exercise_id
    assert result[0].name == "Жим лежа"
    assert fake_exercise_repo.exercises == {}


async def test_get_all_group_key(fake_exercise_repo, fake_cache):
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)
    await service.get_all(muscle_group="Грудь")
    assert fake_cache.set_calls[0][0] == "cache:exercises:group:грудь"


async def test_get_or_create_invalidates_cache(fake_exercise_repo, fake_cache):
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)
    await service.get_or_create(name="Жим лежа", muscle_group="Грудь")
    assert fake_cache.delete_pattern_calls == ["cache:exercises:*"]


async def test_get_or_create_existing_no_invalidation(fake_exercise_repo, fake_cache):
    service = ExerciseService(repo=fake_exercise_repo, cache=fake_cache)
    await service.get_or_create(name="Жим лежа", muscle_group="Грудь")  # создаст
    fake_cache.delete_pattern_calls.clear()
    await service.get_or_create(name="Жим лежа", muscle_group="Грудь")  # вернёт существующее
    assert fake_cache.delete_pattern_calls == []
