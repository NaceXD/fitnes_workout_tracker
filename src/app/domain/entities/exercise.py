from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass
class Exercise:
    name: str
    muscle_group: str
    id: UUID = field(default_factory=uuid4)
    description: str | None = None
