from datetime import date
from uuid import uuid4

import pytest

from app.application.services import ReportService
from app.domain.entities import ReportSummary
from app.exceptions import InvalidDateRangeError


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
