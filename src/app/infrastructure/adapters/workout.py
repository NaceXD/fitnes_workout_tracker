from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import Workout, WorkoutSet
from app.infrastructure.models import WorkoutORM, WorkoutSetORM


class WorkoutPostgresAdapter:
    def __init__(self, session: AsyncSession):
        self._session = session

    def _to_domain(self, orm: WorkoutORM) -> Workout:
        return Workout(
            id=orm.id,
            user_id=orm.user_id,
            title=orm.title,
            performed_at=orm.performed_at,
            notes=orm.notes,
        )

    async def create_workout(self, workout: Workout, sets: list[WorkoutSet]) -> Workout:
        workout_orm = WorkoutORM(
            id=workout.id,
            user_id=workout.user_id,
            title=workout.title,
            performed_at=workout.performed_at,
            notes=workout.notes,
        )
        self._session.add(workout_orm)
        await self._session.flush()

        for s in sets:
            set_orm = WorkoutSetORM(
                id=s.id,
                workout_id=workout_orm.id,
                exercise_id=s.exercise_id,
                sets=s.sets,
                reps=s.reps,
                weight=s.weight,
            )
            self._session.add(set_orm)

        await self._session.commit()

        return self._to_domain(orm=workout_orm)

    async def get_all_by_user(self, user_id: UUID) -> list[Workout]:
        stmt = select(WorkoutORM).where(WorkoutORM.user_id == user_id)
        result = await self._session.execute(stmt)

        orm_list = result.scalars().all()

        return [self._to_domain(orm=orm) for orm in orm_list]

    async def get_by_id(self, workout_id: UUID, user_id: UUID) -> Workout | None:
        stmt = select(WorkoutORM).where(WorkoutORM.id == workout_id, WorkoutORM.user_id == user_id)
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()

        return self._to_domain(orm=orm) if orm else None
