from datetime import date
from uuid import UUID

from app.domain.entities import ExerciseProgress, PersonalRecord, ReportSummary, TopExercise
from app.domain.ports import ReportRepository
from app.exceptions import ExerciseNotFoundError, InvalidDateRangeError


class ReportService:
    def __init__(self, repo: ReportRepository):
        self._repo = repo

    async def get_summary(self, user_id: UUID, from_date: date, to_date: date) -> ReportSummary:
        if from_date > to_date:
            raise InvalidDateRangeError(from_date=from_date, to_date=to_date)
        return await self._repo.get_summary(user_id=user_id, from_date=from_date, to_date=to_date)

    async def get_personal_records(self, user_id: UUID) -> list[PersonalRecord]:
        return await self._repo.get_personal_records(user_id=user_id)

    async def get_exercise_progress(self, user_id: UUID, exercise_id: UUID) -> ExerciseProgress:
        result = await self._repo.get_exercise_progress(user_id=user_id, exercise_id=exercise_id)
        if result is None:
            raise ExerciseNotFoundError(exercise_id=exercise_id)
        return result

    async def get_top_exercises(self, user_id: UUID, limit: int) -> list[TopExercise]:
        return await self._repo.get_top_exercises(user_id=user_id, limit=limit)
