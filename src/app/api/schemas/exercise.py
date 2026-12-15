from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ExerciseCreateRequest(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    muscle_group: str = Field(min_length=3, max_length=100)
    description: str | None = Field(max_length=1000, default=None)


class ExerciseResponse(BaseModel):
    id: UUID
    name: str
    muscle_group: str
    description: str | None
    model_config = ConfigDict(from_attributes=True)
