from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api import AuthServiceDep, UserServiceDep
from app.api.schemas import TokenResponse, UserRegisterRequest, UserResponse
from app.exceptions import EmailAlreadyExistsError, InvalidCredentialsError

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


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def login(
    request: Request,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: AuthServiceDep,
):
    client_ip = request.client.host if request.client else "unknown"
    try:
        token = await service.login(
            email=form_data.username,
            password=form_data.password,
            client_ip=client_ip,
        )
    except InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный email или пароль"
        ) from e

    return TokenResponse(access_token=token)
