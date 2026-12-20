from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ReportSummaryResponse(BaseModel):
    from_date: date
    to_date: date
    workouts_count: int
    total_volume: float
    total_sets: int
    total_reps: int

    model_config = ConfigDict(from_attributes=True)


class PersonalRecordResponse(BaseModel):
    exercise_id: UUID
    exercise_name: str
    max_weight: float
    achieved_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ExerciseProgressPointResponse(BaseModel):
    performed_at: datetime
    max_weight: float

    model_config = ConfigDict(from_attributes=True)


class ExerciseProgressResponse(BaseModel):
    exercise_id: UUID
    exercise_name: str
    points: list[ExerciseProgressPointResponse]

    model_config = ConfigDict(from_attributes=True)


class TopExerciseResponse(BaseModel):
    exercise_id: UUID
    exercise_name: str
    total_volume: float
    total_sets: int
    usage_count: int

    model_config = ConfigDict(from_attributes=True)
