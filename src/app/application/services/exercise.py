from uuid import UUID

from app.domain.entities import Exercise
from app.domain.ports import ExerciseRepository
from app.exceptions import ExerciseAlreadyExistsError, ExerciseNotFoundError


class ExerciseService:
    def __init__(self, repo: ExerciseRepository):
        self._repo = repo

    async def get_or_create(
        self, name: str, muscle_group: str, description: str | None = None
    ) -> Exercise:
        existing = await self._repo.get_by_name_and_group(name=name, muscle_group=muscle_group)
        if existing:
            return existing
        exercise = Exercise(name=name, muscle_group=muscle_group, description=description)
        try:
            return await self._repo.create(exercise=exercise)
        except ExerciseAlreadyExistsError:
            existing = await self._repo.get_by_name_and_group(name=name, muscle_group=muscle_group)
            if existing:
                return existing
            raise

    async def get_all(self, muscle_group: str | None = None) -> list[Exercise]:
        return await self._repo.get_all(muscle_group=muscle_group)

    async def get_by_id(self, exercise_id: UUID) -> Exercise | None:
        exercise = await self._repo.get_by_id(exercise_id=exercise_id)
        if exercise is None:
            raise ExerciseNotFoundError(exercise_id=exercise_id)
        return exercise
