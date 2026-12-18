from uuid import UUID

from sqlalchemy import delete, select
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
            sets=[self._to_domain_set(s) for s in orm.sets],
        )

    def _to_domain_set(self, orm: WorkoutSetORM) -> WorkoutSet:
        return WorkoutSet(
            id=orm.id,
            workout_id=orm.workout_id,
            exercise_id=orm.exercise_id,
            sets=orm.sets,
            reps=orm.reps,
            weight=orm.weight,
            position=orm.position,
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
                position=s.position,
            )
            self._session.add(set_orm)

        await self._session.commit()

        return Workout(
            id=workout_orm.id,
            user_id=workout_orm.user_id,
            title=workout_orm.title,
            performed_at=workout_orm.performed_at,
            notes=workout_orm.notes,
            sets=sets,
        )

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

    async def update_workout(self, workout: Workout, sets: list[WorkoutSet]) -> Workout | None:
        stmt = select(WorkoutORM).where(
            WorkoutORM.id == workout.id,
            WorkoutORM.user_id == workout.user_id,
        )
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        if orm is None:
            return None

        orm.title = workout.title
        orm.performed_at = workout.performed_at
        orm.notes = workout.notes

        await self._session.execute(
            delete(WorkoutSetORM).where(WorkoutSetORM.workout_id == workout.id)
        )

        for s in sets:
            set_orm = WorkoutSetORM(
                id=s.id,
                workout_id=orm.id,
                exercise_id=s.exercise_id,
                sets=s.sets,
                reps=s.reps,
                weight=s.weight,
                position=s.position,
            )
            self._session.add(set_orm)

        await self._session.commit()

        return Workout(
            id=orm.id,
            user_id=orm.user_id,
            title=orm.title,
            performed_at=orm.performed_at,
            notes=orm.notes,
            sets=sets,
        )

    async def delete_workout(self, workout_id: UUID, user_id: UUID) -> bool:
        stmt = (
            delete(WorkoutORM)
            .where(WorkoutORM.id == workout_id, WorkoutORM.user_id == user_id)
            .returning(WorkoutORM.id)
        )
        result = await self._session.execute(stmt)
        deleted = result.scalar_one_or_none() is not None
        await self._session.commit()
        return deleted
