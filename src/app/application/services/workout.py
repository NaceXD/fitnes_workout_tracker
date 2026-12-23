from datetime import datetime
from uuid import UUID

import structlog

from app.domain.entities import Workout, WorkoutSet
from app.domain.ports import WorkoutRepository
from app.exceptions import WorkoutNotFoundError

logger = structlog.get_logger(__name__)


class WorkoutService:
    def __init__(self, repo: WorkoutRepository):
        self._repo = repo

    async def create_workout(
        self,
        user_id: UUID,
        title: str,
        performed_at: datetime,
        sets_data: list[dict],
        notes: str | None = None,
    ) -> Workout:
        workout = Workout(user_id=user_id, title=title, performed_at=performed_at, notes=notes)
        sets = [
            WorkoutSet(
                workout_id=workout.id,
                exercise_id=item["exercise_id"],
                sets=item["sets"],
                reps=item["reps"],
                weight=item["weight"],
                position=index,
            )
            for index, item in enumerate(sets_data)
        ]

        created = await self._repo.create_workout(workout=workout, sets=sets)
        logger.info(
            "workout.created",
            workout_id=str(created.id),
            user_id=str(user_id),
            title=title,
        )
        return created

    async def get_user_workouts(self, user_id: UUID) -> list[Workout]:
        return await self._repo.get_all_by_user(user_id=user_id)

    async def get_workout(self, workout_id: UUID, user_id: UUID) -> Workout:
        workout = await self._repo.get_by_id(workout_id=workout_id, user_id=user_id)
        if not workout:
            raise WorkoutNotFoundError(workout_id=workout_id)
        return workout

    async def update_workout(
        self,
        workout_id: UUID,
        user_id: UUID,
        title: str,
        performed_at: datetime,
        sets_data: list[dict],
        notes: str | None = None,
    ) -> Workout:
        workout = await self._repo.get_by_id(workout_id=workout_id, user_id=user_id)
        if workout is None:
            raise WorkoutNotFoundError(workout_id=workout_id)
        update = Workout(
            id=workout.id, user_id=user_id, title=title, performed_at=performed_at, notes=notes
        )
        sets = [
            WorkoutSet(
                workout_id=workout.id,
                exercise_id=item["exercise_id"],
                sets=item["sets"],
                reps=item["reps"],
                weight=item["weight"],
                position=index,
            )
            for index, item in enumerate(sets_data)
        ]
        result = await self._repo.update_workout(workout=update, sets=sets)
        if result is None:
            raise WorkoutNotFoundError(workout_id=workout_id)
        logger.info(
            "workout.updated",
            workout_id=str(workout_id),
            user_id=str(user_id),
        )

        return result

    async def delete_workout(self, workout_id: UUID, user_id: UUID) -> None:
        result = await self._repo.delete_workout(workout_id=workout_id, user_id=user_id)
        if not result:
            raise WorkoutNotFoundError(workout_id=workout_id)
        logger.info("workout.deleted", workout_id=str(workout_id), user_id=str(user_id))
