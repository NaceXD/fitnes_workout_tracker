from datetime import date

from fastapi import APIRouter

from app.api import CurrentUserDep, ReportServiceDep
from app.api.schemas import ReportSummaryResponse

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/summary", response_model=ReportSummaryResponse)
async def summary_get(
    from_date: date, to_date: date, service: ReportServiceDep, current_user: CurrentUserDep
):
    return await service.get_summary(user_id=current_user.id, from_date=from_date, to_date=to_date)
