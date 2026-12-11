from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass
class WorkoutSet:
    workout_id: UUID
    exercise_id: UUID
    sets: int
    reps: int
    weight: float
    id: UUID = field(default_factory=uuid4)
