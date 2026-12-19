from datetime import date
from typing import Protocol
from uuid import UUID

from app.domain.entities import ReportSummary


class ReportRepository(Protocol):
    async def get_summary(self, user_id: UUID, from_date: date, to_date: date) -> ReportSummary: ...
