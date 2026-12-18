from uuid import UUID

from fastapi import APIRouter, status

from app.api import CurrentUserDep, WorkoutServiceDep
from app.api.schemas import WorkoutCreateRequest, WorkoutResponse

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
    return await service.get_workout(workout_id=workout_id, user_id=current_user.id)


@router.put("/{workout_id}", response_model=WorkoutResponse)
async def workout_update(
    workout_id: UUID,
    payload: WorkoutCreateRequest,
    service: WorkoutServiceDep,
    current_user: CurrentUserDep,
):
    sets_data = [s.model_dump() for s in payload.sets]
    return await service.update_workout(
        workout_id=workout_id,
        user_id=current_user.id,
        title=payload.title,
        performed_at=payload.performed_at,
        sets_data=sets_data,
        notes=payload.notes,
    )


@router.delete("/{workout_id}", status_code=status.HTTP_204_NO_CONTENT)
async def workout_delete(
    workout_id: UUID, service: WorkoutServiceDep, current_user: CurrentUserDep
):
    await service.delete_workout(workout_id=workout_id, user_id=current_user.id)
