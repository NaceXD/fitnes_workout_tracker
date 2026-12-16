from uuid import UUID

from fastapi import APIRouter, status

from app.api.deps import ExerciseServiceDep
from app.api.schemas import ExerciseCreateRequest, ExerciseResponse

router = APIRouter(prefix="/exercises", tags=["exercises"])


@router.post("/", response_model=ExerciseResponse, status_code=status.HTTP_201_CREATED)
async def create_exercise(payload: ExerciseCreateRequest, service: ExerciseServiceDep):
    return await service.get_or_create(
        name=payload.name, muscle_group=payload.muscle_group, description=payload.description
    )


@router.get("/", response_model=list[ExerciseResponse])
async def get_exercises(service: ExerciseServiceDep, muscle_group: str | None = None):
    return await service.get_all(muscle_group=muscle_group)


@router.get("/{exercise_id}", response_model=ExerciseResponse)
async def get_exercise(exercise_id: UUID, service: ExerciseServiceDep):
    return await service.get_by_id(exercise_id=exercise_id)
