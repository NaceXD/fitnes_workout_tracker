from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID


@dataclass
class ReportSummary:
    from_date: date
    to_date: date
    workouts_count: int
    total_volume: float
    total_sets: int
    total_reps: int


@dataclass
class PersonalRecord:
    exercise_id: UUID
    exercise_name: str
    max_weight: float
    achieved_at: datetime


@dataclass
class ExerciseProgressPoint:
    performed_at: datetime
    max_weight: float


@dataclass
class ExerciseProgress:
    exercise_id: UUID
    exercise_name: str
    points: list[ExerciseProgressPoint]


@dataclass
class TopExercise:
    exercise_id: UUID
    exercise_name: str
    total_volume: float
    total_sets: int
    usage_count: int
