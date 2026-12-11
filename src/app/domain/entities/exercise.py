from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass
class Exercise:
    name: str
    id: UUID = field(default_factory=uuid4)
    description: str | None = None
    muscle_group: str | None = None
