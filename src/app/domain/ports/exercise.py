from typing import Protocol
from uuid import UUID

from app.domain.entities import Exercise


class ExerciseRepository(Protocol):
    async def create(self, exercise: Exercise) -> Exercise: ...
    async def get_all(self, muscle_group: str | None = None) -> list[Exercise]: ...
    async def get_by_id(self, exercise_id: UUID) -> Exercise | None: ...
