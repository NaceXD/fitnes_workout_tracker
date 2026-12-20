from datetime import UTC, date, datetime, time, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import (
    ExerciseProgress,
    ExerciseProgressPoint,
    PersonalRecord,
    ReportSummary,
    TopExercise,
)
from app.infrastructure.models import ExerciseORM, WorkoutORM, WorkoutSetORM


class ReportPostgresAdapter:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_summary(self, user_id: UUID, from_date: date, to_date: date) -> ReportSummary:
        from_dt = datetime.combine(from_date, time.min, tzinfo=UTC)
        to_dt = datetime.combine(to_date + timedelta(days=1), time.min, tzinfo=UTC)

        stmt = (
            select(
                func.count(WorkoutORM.id.distinct()).label("workouts_count"),
                func.coalesce(
                    func.sum(WorkoutSetORM.weight * WorkoutSetORM.reps * WorkoutSetORM.sets), 0.0
                ).label("total_volume"),
                func.coalesce(func.sum(WorkoutSetORM.sets), 0).label("total_sets"),
                func.coalesce(func.sum(WorkoutSetORM.reps * WorkoutSetORM.sets), 0).label(
                    "total_reps"
                ),
            )
            .select_from(WorkoutORM)
            .outerjoin(WorkoutSetORM)
            .where(
                WorkoutORM.user_id == user_id,
                WorkoutORM.performed_at >= from_dt,
                WorkoutORM.performed_at < to_dt,
            )
        )

        result = await self._session.execute(stmt)

        row = result.one()

        return ReportSummary(
            from_date=from_date,
            to_date=to_date,
            workouts_count=row.workouts_count,
            total_volume=float(row.total_volume),
            total_sets=row.total_sets,
            total_reps=row.total_reps,
        )

    async def get_personal_records(self, user_id: UUID) -> list[PersonalRecord]:
        stmt = (
            select(
                WorkoutSetORM.exercise_id,
                ExerciseORM.name.label("exercise_name"),
                WorkoutSetORM.weight,
                WorkoutORM.performed_at,
            )
            .select_from(WorkoutSetORM)
            .join(WorkoutORM, WorkoutORM.id == WorkoutSetORM.workout_id)
            .join(ExerciseORM, ExerciseORM.id == WorkoutSetORM.exercise_id)
            .where(WorkoutORM.user_id == user_id)
            .ext(distinct_on(WorkoutSetORM.exercise_id))
            .order_by(
                WorkoutSetORM.exercise_id,
                WorkoutSetORM.weight.desc(),
                WorkoutORM.performed_at.asc(),
            )
        )

        result = await self._session.execute(stmt)

        rows = result.all()
        return [
            PersonalRecord(
                exercise_id=row.exercise_id,
                exercise_name=row.exercise_name,
                max_weight=row.weight,
                achieved_at=row.performed_at,
            )
            for row in rows
        ]

    async def get_exercise_progress(
        self, user_id: UUID, exercise_id: UUID
    ) -> ExerciseProgress | None:
        ex_stmt = select(ExerciseORM.id, ExerciseORM.name).where(ExerciseORM.id == exercise_id)
        ex_row = (await self._session.execute(ex_stmt)).one_or_none()
        if ex_row is None:
            return None
        stmt = (
            select(
                WorkoutORM.performed_at,
                func.max(WorkoutSetORM.weight).label("max_weight"),
            )
            .select_from(WorkoutSetORM)
            .join(WorkoutORM, WorkoutORM.id == WorkoutSetORM.workout_id)
            .where(
                WorkoutORM.user_id == user_id,
                WorkoutSetORM.exercise_id == exercise_id,
            )
            .group_by(WorkoutORM.id, WorkoutORM.performed_at)
            .order_by(WorkoutORM.performed_at.asc())
        )
        rows = (await self._session.execute(stmt)).all()
        points = [
            ExerciseProgressPoint(performed_at=row.performed_at, max_weight=row.max_weight)
            for row in rows
        ]
        return ExerciseProgress(exercise_id=exercise_id, exercise_name=ex_row.name, points=points)

    async def get_top_exercises(self, user_id: UUID, limit: int) -> list[TopExercise]:
        volume_expr = func.coalesce(
            func.sum(WorkoutSetORM.weight * WorkoutSetORM.reps * WorkoutSetORM.sets), 0.0
        ).label("total_volume")

        stmt = (
            select(
                ExerciseORM.id.label("exercise_id"),
                ExerciseORM.name.label("exercise_name"),
                volume_expr,
                func.coalesce(func.sum(WorkoutSetORM.sets), 0).label("total_sets"),
                func.count(WorkoutORM.id.distinct()).label("usage_count"),
            )
            .select_from(WorkoutSetORM)
            .join(WorkoutORM, WorkoutORM.id == WorkoutSetORM.workout_id)
            .join(ExerciseORM, ExerciseORM.id == WorkoutSetORM.exercise_id)
            .where(WorkoutORM.user_id == user_id)
            .group_by(ExerciseORM.id, ExerciseORM.name)
            .order_by(volume_expr.desc())
            .limit(limit)
        )
        rows = (await self._session.execute(stmt)).all()

        return [
            TopExercise(
                exercise_id=row.exercise_id,
                exercise_name=row.exercise_name,
                total_volume=float(row.total_volume),
                total_sets=row.total_sets,
                usage_count=row.usage_count,
            )
            for row in rows
        ]
