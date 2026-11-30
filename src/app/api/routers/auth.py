from fastapi import APIRouter, HTTPException, status

from app.api import UserServiceDep
from app.api.schemas import UserRegisterRequest, UserResponse
from app.application.exceptions import EmailAlreadyExistsError

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def registration(payload: UserRegisterRequest, service: UserServiceDep):
    try:
        user = await service.register(email=payload.email, password=payload.password)
    except EmailAlreadyExistsError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"message": str(e), "field": "email", "value": e.email},
        ) from e
    return user
