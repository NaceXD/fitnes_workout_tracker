from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.api import CurrentUserDep, ReportServiceDep
from app.api.schemas import (
    ExerciseProgressResponse,
    PersonalRecordResponse,
    ReportSummaryResponse,
    TopExerciseResponse,
)

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/summary", response_model=ReportSummaryResponse)
async def summary_get(
    from_date: date, to_date: date, service: ReportServiceDep, current_user: CurrentUserDep
):
    return await service.get_summary(user_id=current_user.id, from_date=from_date, to_date=to_date)


@router.get("/records", response_model=list[PersonalRecordResponse])
async def get_records(service: ReportServiceDep, current_user: CurrentUserDep):
    return await service.get_personal_records(user_id=current_user.id)


@router.get("/progress/{exercise_id}", response_model=ExerciseProgressResponse)
async def get_exercise_progress(
    service: ReportServiceDep, current_user: CurrentUserDep, exercise_id: UUID
):
    return await service.get_exercise_progress(user_id=current_user.id, exercise_id=exercise_id)


@router.get("/top-exercises", response_model=list[TopExerciseResponse])
async def get_top_exercises(
    service: ReportServiceDep,
    current_user: CurrentUserDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return await service.get_top_exercises(user_id=current_user.id, limit=limit)
