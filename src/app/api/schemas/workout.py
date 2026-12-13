from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class WorkoutSetCreate(BaseModel):
    exercise_id: UUID
    sets: int = Field(gt=0)
    reps: int = Field(gt=0)
    weight: float = Field(ge=0)


class WorkoutCreateRequest(BaseModel):
    title: str
    performed_at: datetime
    notes: str | None = None
    sets: list[WorkoutSetCreate]


class WorkoutResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    performed_at: datetime
    notes: str | None

    model_config = ConfigDict(from_attributes=True)
