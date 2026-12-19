from datetime import date
from uuid import UUID

from app.domain.entities import ReportSummary
from app.domain.ports import ReportRepository
from app.exceptions import InvalidDateRangeError


class ReportService:
    def __init__(self, repo: ReportRepository):
        self._repo = repo

    async def get_summary(self, user_id: UUID, from_date: date, to_date: date) -> ReportSummary:
        if from_date > to_date:
            raise InvalidDateRangeError(from_date=from_date, to_date=to_date)
        return await self._repo.get_summary(user_id=user_id, from_date=from_date, to_date=to_date)
