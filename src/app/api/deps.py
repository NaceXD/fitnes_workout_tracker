from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services import UserService
from app.database import get_session
from app.infrastructure.adapters import Argon2PasswordHasher, UserPostgresAdapter

_hasher = Argon2PasswordHasher()


def get_user_service(session: Annotated[AsyncSession, Depends(get_session)]) -> UserService:
    adapter = UserPostgresAdapter(session=session)
    return UserService(repo=adapter, hasher=_hasher)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
