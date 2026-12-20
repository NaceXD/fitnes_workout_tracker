from datetime import UTC, date, datetime, time, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import ReportSummary
from app.infrastructure.models import WorkoutORM, WorkoutSetORM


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
