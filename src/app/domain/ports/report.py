from datetime import date
from typing import Protocol
from uuid import UUID

from app.domain.entities import (
    ExerciseProgress,
    PersonalRecord,
    ReportSummary,
    TopExercise,
)


class ReportRepository(Protocol):
    async def get_summary(self, user_id: UUID, from_date: date, to_date: date) -> ReportSummary: ...
    async def get_personal_records(self, user_id: UUID) -> list[PersonalRecord]: ...
    async def get_exercise_progress(
        self, user_id: UUID, exercise_id: UUID
    ) -> ExerciseProgress | None: ...
    async def get_top_exercises(self, user_id: UUID, limit: int) -> list[TopExercise]: ...
