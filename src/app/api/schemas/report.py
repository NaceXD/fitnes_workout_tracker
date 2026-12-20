from datetime import date

from pydantic import BaseModel, ConfigDict


class ReportSummaryResponse(BaseModel):
    from_date: date
    to_date: date
    workouts_count: int
    total_volume: float
    total_sets: int
    total_reps: int

    model_config = ConfigDict(from_attributes=True)
