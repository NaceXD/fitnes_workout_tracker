from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from app.api import CurrentUserDep, WorkoutServiceDep
from app.api.schemas import WorkoutCreateRequest, WorkoutResponse
from app.application.exceptions import WorkoutNotFoundError

router = APIRouter(prefix="/workouts", tags=["workouts"])


@router.post("/", response_model=WorkoutResponse, status_code=status.HTTP_201_CREATED)
async def workout_create(
    payload: WorkoutCreateRequest, service: WorkoutServiceDep, current_user: CurrentUserDep
):
    sets_data = [s.model_dump() for s in payload.sets]
    return await service.create_workout(
        user_id=current_user.id,
        title=payload.title,
        performed_at=payload.performed_at,
        sets_data=sets_data,
        notes=payload.notes,
    )


@router.get("/", response_model=list[WorkoutResponse])
async def get_workouts(service: WorkoutServiceDep, current_user: CurrentUserDep):
    return await service.get_user_workouts(user_id=current_user.id)


@router.get("/{workout_id}", response_model=WorkoutResponse)
async def workout_get(workout_id: UUID, service: WorkoutServiceDep, current_user: CurrentUserDep):
    try:
        return await service.get_workout(workout_id=workout_id, user_id=current_user.id)
    except WorkoutNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Тренировка не найдена"
        ) from e
