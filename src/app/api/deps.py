from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.security import get_current_user
from app.application.services import (
    AuthService,
    ExerciseService,
    ReportService,
    UserService,
    WorkoutService,
)
from app.database import get_session
from app.domain.entities import User
from app.infrastructure.adapters import (
    Argon2PasswordHasher,
    ExercisePostgresAdapter,
    JwtTokenProvider,
    ReportPostgresAdapter,
    UserPostgresAdapter,
    WorkoutPostgresAdapter,
)
from app.infrastructure.redis import get_redis

_hasher = Argon2PasswordHasher()


def get_user_service(session: Annotated[AsyncSession, Depends(get_session)]) -> UserService:
    adapter = UserPostgresAdapter(session=session)
    return UserService(repo=adapter, hasher=_hasher)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


def get_auth_service(session: Annotated[AsyncSession, Depends(get_session)]) -> AuthService:
    adapter = UserPostgresAdapter(session=session)
    token_provider = JwtTokenProvider()
    return AuthService(repo=adapter, hasher=_hasher, token_provider=token_provider)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]

CurrentUserDep = Annotated[User, Depends(get_current_user)]


def get_workout_service(session: Annotated[AsyncSession, Depends(get_session)]) -> WorkoutService:
    adapter = WorkoutPostgresAdapter(session=session)
    return WorkoutService(repo=adapter)


WorkoutServiceDep = Annotated[WorkoutService, Depends(get_workout_service)]


def get_exercise_service(session: Annotated[AsyncSession, Depends(get_session)]) -> ExerciseService:
    adapter = ExercisePostgresAdapter(session=session)
    return ExerciseService(repo=adapter)


ExerciseServiceDep = Annotated[ExerciseService, Depends(get_exercise_service)]


def get_report_service(session: Annotated[AsyncSession, Depends(get_session)]) -> ReportService:
    adapter = ReportPostgresAdapter(session=session)
    return ReportService(repo=adapter)


ReportServiceDep = Annotated[ReportService, Depends(get_report_service)]

RedisDep = Annotated[Redis, Depends(get_redis)]
