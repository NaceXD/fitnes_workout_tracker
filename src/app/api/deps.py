from typing import Annotated, cast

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
from app.application.services.auth import AuthLimits
from app.config import settings
from app.database import get_session
from app.domain.entities import User
from app.infrastructure.adapters import (
    Argon2PasswordHasher,
    ExercisePostgresAdapter,
    JwtTokenProvider,
    RedisBruteForceProtector,
    RedisCache,
    RedisRateLimiter,
    ReportPostgresAdapter,
    UserPostgresAdapter,
    WorkoutPostgresAdapter,
)
from app.infrastructure.protocols import RedisLike
from app.infrastructure.redis import get_redis, get_redis_health

_hasher = Argon2PasswordHasher()


def get_user_service(session: Annotated[AsyncSession, Depends(get_session)]) -> UserService:
    adapter = UserPostgresAdapter(session=session)
    return UserService(repo=adapter, hasher=_hasher)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


def get_auth_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> AuthService:
    adapter = UserPostgresAdapter(session=session)
    token_provider = JwtTokenProvider()
    limits = AuthLimits(
        login_ip_limit=settings.login_ip_limit,
        login_email_limit=settings.login_email_limit,
        login_window_seconds=settings.login_window_seconds,
        brute_force_max_failures=settings.brute_force_max_failures,
        brute_force_block_seconds=settings.brute_force_block_seconds,
    )
    redis_client = cast(RedisLike, redis)
    return AuthService(
        repo=adapter,
        hasher=_hasher,
        token_provider=token_provider,
        rate_limiter=RedisRateLimiter(redis=redis_client),
        brute_force=RedisBruteForceProtector(redis=redis_client),
        limits=limits,
    )


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]

CurrentUserDep = Annotated[User, Depends(get_current_user)]


def get_workout_service(session: Annotated[AsyncSession, Depends(get_session)]) -> WorkoutService:
    adapter = WorkoutPostgresAdapter(session=session)
    return WorkoutService(repo=adapter)


WorkoutServiceDep = Annotated[WorkoutService, Depends(get_workout_service)]


def get_exercise_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> ExerciseService:
    adapter = ExercisePostgresAdapter(session=session)
    cache = RedisCache(redis=cast(RedisLike, redis))
    return ExerciseService(repo=adapter, cache=cache)


ExerciseServiceDep = Annotated[ExerciseService, Depends(get_exercise_service)]


def get_report_service(session: Annotated[AsyncSession, Depends(get_session)]) -> ReportService:
    adapter = ReportPostgresAdapter(session=session)
    return ReportService(repo=adapter)


ReportServiceDep = Annotated[ReportService, Depends(get_report_service)]

RedisDep = Annotated[Redis, Depends(get_redis)]
RedisHealthDep = Annotated[Redis, Depends(get_redis_health)]
