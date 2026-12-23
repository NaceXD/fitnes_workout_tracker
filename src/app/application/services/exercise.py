import json
from uuid import UUID

import structlog

from app.domain.entities import Exercise
from app.domain.ports import Cache, ExerciseRepository
from app.exceptions import ExerciseAlreadyExistsError, ExerciseNotFoundError

logger = structlog.get_logger(__name__)
CACHE_TTL_SECONDS = 300
CACHE_ALL_KEY = "cache:exercises:all"


def _group_key(muscle_group: str) -> str:
    return f"cache:exercises:group:{muscle_group.lower()}"


def _exercise_to_dict(exercise: Exercise) -> dict:
    return {
        "id": str(exercise.id),
        "name": exercise.name,
        "muscle_group": exercise.muscle_group,
        "description": exercise.description,
    }


def _dict_to_exercise(data: dict) -> Exercise:
    return Exercise(
        id=UUID(data["id"]),
        name=data["name"],
        muscle_group=data["muscle_group"],
        description=data["description"],
    )


class ExerciseService:
    def __init__(self, repo: ExerciseRepository, cache: Cache):
        self._repo = repo
        self._cache = cache

    async def get_or_create(
        self, name: str, muscle_group: str, description: str | None = None
    ) -> Exercise:
        existing = await self._repo.get_by_name_and_group(name=name, muscle_group=muscle_group)
        if existing:
            return existing
        exercise = Exercise(name=name, muscle_group=muscle_group, description=description)
        try:
            created = await self._repo.create(exercise=exercise)
            await self._cache.delete_pattern("cache:exercises:*")
            logger.info(
                "exercise.created",
                exercise_id=str(created.id),
                name=name,
                muscle_group=muscle_group,
            )
            return created

        except ExerciseAlreadyExistsError:
            existing = await self._repo.get_by_name_and_group(name=name, muscle_group=muscle_group)
            if existing:
                return existing
            raise

    async def get_all(self, muscle_group: str | None = None) -> list[Exercise]:
        key = CACHE_ALL_KEY if muscle_group is None else _group_key(muscle_group=muscle_group)

        cached = await self._cache.get(key)
        if cached is not None:
            return [_dict_to_exercise(d) for d in json.loads(cached)]

        exercises = await self._repo.get_all(muscle_group=muscle_group)
        payload = json.dumps([_exercise_to_dict(e) for e in exercises])
        await self._cache.set(key=key, value=payload, ttl=CACHE_TTL_SECONDS)
        return exercises

    async def get_by_id(self, exercise_id: UUID) -> Exercise:
        exercise = await self._repo.get_by_id(exercise_id=exercise_id)
        if exercise is None:
            raise ExerciseNotFoundError(exercise_id=exercise_id)
        return exercise
