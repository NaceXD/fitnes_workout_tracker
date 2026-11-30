from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services import UserService
from app.database import get_session
from app.infrastructure.adapters import UserPostgresAdapter


def get_user_service(session: Annotated[AsyncSession, Depends(get_session)]) -> UserService:
    adapter = UserPostgresAdapter(session=session)
    return UserService(repo=adapter)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
