from typing import Protocol
from uuid import UUID

from app.domain.entities import Workout, WorkoutSet


class WorkoutRepository(Protocol):
    async def create_workout(self, workout: Workout, sets: list[WorkoutSet]) -> Workout: ...
    async def get_all_by_user(self, user_id: UUID) -> list[Workout]: ...
    async def get_by_id(self, workout_id: UUID, user_id: UUID) -> Workout | None: ...
