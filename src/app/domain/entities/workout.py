from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from app.domain.entities.workout_set import WorkoutSet


@dataclass
class Workout:
    user_id: UUID
    title: str
    performed_at: datetime
    id: UUID = field(default_factory=uuid4)
    notes: str | None = None
    sets: list[WorkoutSet] = field(default_factory=list)
