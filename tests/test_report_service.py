from datetime import date, datetime
from uuid import uuid4

import pytest

from app.application.services import ReportService
from app.domain.entities import (
    ExerciseProgress,
    ExerciseProgressPoint,
    PersonalRecord,
    ReportSummary,
    TopExercise,
)
from app.exceptions import ExerciseNotFoundError, InvalidDateRangeError


async def test_get_summary_success(fake_report_repo):
    expected = ReportSummary(
        from_date=date(2026, 12, 14),
        to_date=date(2026, 12, 16),
        workouts_count=5,
        total_volume=12345.5,
        total_sets=30,
        total_reps=200,
    )
    fake_report_repo._summary = expected
    service = ReportService(repo=fake_report_repo)
    user_id = uuid4()
    response = await service.get_summary(
        user_id=user_id, from_date=expected.from_date, to_date=expected.to_date
    )
    assert response == expected
    assert fake_report_repo.last_call == (user_id, expected.from_date, expected.to_date)


async def test_get_summary_invalid_range(fake_report_repo):
    service = ReportService(repo=fake_report_repo)
    user_id = uuid4()
    from_date = date(2026, 12, 14)
    to_date = date(2026, 11, 12)
    with pytest.raises(InvalidDateRangeError):
        await service.get_summary(user_id=user_id, from_date=from_date, to_date=to_date)


async def test_get_summary_same_day(fake_report_repo):
    service = ReportService(repo=fake_report_repo)
    user_id = uuid4()
    from_date = date(2026, 12, 12)
    to_date = date(2026, 12, 12)
    response = await service.get_summary(user_id=user_id, from_date=from_date, to_date=to_date)
    assert response.to_date == to_date
    assert response.from_date == from_date
    assert fake_report_repo.last_call == (user_id, from_date, to_date)


async def test_get_personal_records_success(fake_report_repo):
    service = ReportService(repo=fake_report_repo)
    user_id = uuid4()
    exercise_id = uuid4()
    fake_report_repo._records = [
        PersonalRecord(
            exercise_id=exercise_id,
            exercise_name="Тест упражнение",
            max_weight=60.0,
            achieved_at=datetime(2026, 12, 14, 13, 00, 00),
        )
    ]
    response = await service.get_personal_records(user_id=user_id)
    assert len(fake_report_repo._records) == 1
    assert len(response) == 1
    assert response == fake_report_repo._records


async def test_get_exercise_progress_success(fake_report_repo):
    service = ReportService(repo=fake_report_repo)
    exercise_id = uuid4()
    user_id = uuid4()
    fake_report_repo._progress = ExerciseProgress(
        exercise_id=exercise_id,
        exercise_name="Тест упражнение",
        points=[
            ExerciseProgressPoint(performed_at=datetime(2026, 12, 11, 10, 15, 00), max_weight=60.0)
        ],
    )
    response = await service.get_exercise_progress(user_id=user_id, exercise_id=exercise_id)
    assert response == fake_report_repo._progress


async def test_get_exercise_progress_not_found(fake_report_repo):
    service = ReportService(repo=fake_report_repo)

    with pytest.raises(ExerciseNotFoundError):
        await service.get_exercise_progress(user_id=uuid4(), exercise_id=uuid4())


async def test_get_top_exercises_success(fake_report_repo):
    service = ReportService(repo=fake_report_repo)
    ex1_id = uuid4()
    ex2_id = uuid4()
    user_id = uuid4()
    fake_report_repo._top = [
        TopExercise(
            exercise_id=ex2_id,
            exercise_name="Жим лежа",
            total_volume=10000.0,
            total_sets=3,
            usage_count=2,
        ),
        TopExercise(
            exercise_id=ex1_id,
            exercise_name="Приседание",
            total_volume=3000.0,
            total_sets=5,
            usage_count=3,
        ),
    ]
    response = await service.get_top_exercises(user_id=user_id, limit=10)
    assert response == fake_report_repo._top
