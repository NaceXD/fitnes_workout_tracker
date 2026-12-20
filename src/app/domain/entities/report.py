from dataclasses import dataclass
from datetime import date


@dataclass
class ReportSummary:
    from_date: date
    to_date: date
    workouts_count: int
    total_volume: float
    total_sets: int
    total_reps: int
