from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import Exercise
from app.exceptions import ExerciseAlreadyExistsError
from app.infrastructure.models import ExerciseORM


class ExercisePostgresAdapter:
    def __init__(self, session: AsyncSession):
        self._session = session

    def _to_domain(self, orm: ExerciseORM) -> Exercise:
        return Exercise(
            id=orm.id, name=orm.name, description=orm.description, muscle_group=orm.muscle_group
        )

    async def create(self, exercise: Exercise) -> Exercise:
        exercise_orm = ExerciseORM(
            id=exercise.id,
            name=exercise.name,
            description=exercise.description,
            muscle_group=exercise.muscle_group,
        )
        self._session.add(exercise_orm)
        try:
            await self._session.commit()
        except IntegrityError as e:
            await self._session.rollback()
            if getattr(e.orig, "pgcode", None) == "23505":
                raise ExerciseAlreadyExistsError(
                    name=exercise.name, muscle_group=exercise.muscle_group
                ) from e
            raise
        await self._session.refresh(exercise_orm)
        return self._to_domain(orm=exercise_orm)

    async def get_all(self, muscle_group: str | None = None) -> list[Exercise]:
        stmt = select(ExerciseORM)
        if muscle_group is not None:
            stmt = stmt.where(func.lower(ExerciseORM.muscle_group) == muscle_group.lower())
        result = await self._session.execute(stmt)
        orm_list = result.scalars().all()
        return [self._to_domain(orm=orm) for orm in orm_list]

    async def get_by_id(self, exercise_id: UUID) -> Exercise | None:
        orm = await self._session.get(ExerciseORM, exercise_id)
        return self._to_domain(orm=orm) if orm else None

    async def get_by_name_and_group(self, name: str, muscle_group: str) -> Exercise | None:
        stmt = select(ExerciseORM).where(
            func.lower(ExerciseORM.name) == name.lower(),
            func.lower(ExerciseORM.muscle_group) == muscle_group.lower(),
        )
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        return self._to_domain(orm=orm) if orm else None
