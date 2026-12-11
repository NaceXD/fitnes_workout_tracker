from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


@dataclass
class Workout:
    user_id: UUID
    title: str
    performed_at: datetime
    id: UUID = field(default_factory=uuid4)
    notes: str | None = None
