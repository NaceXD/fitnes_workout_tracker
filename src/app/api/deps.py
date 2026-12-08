from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.security import get_current_user
from app.application.services import AuthService, UserService
from app.database import get_session
from app.domain.entities import User
from app.infrastructure.adapters import Argon2PasswordHasher, JwtTokenProvider, UserPostgresAdapter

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
