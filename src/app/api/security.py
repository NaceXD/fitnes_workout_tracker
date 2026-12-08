from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.exceptions import InvalidCredentialsError
from app.database import get_session
from app.infrastructure.adapters import JwtTokenProvider, UserPostgresAdapter

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")
_token_provider = JwtTokenProvider()


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    try:
        payload = _token_provider.decode_token(token)
        user_id_str = payload.get("sub")
        user_id = UUID(user_id_str)
        adapter = UserPostgresAdapter(session=session)
        user = await adapter.get_by_id(user_id=user_id)
        if not user or not user.is_active:
            raise InvalidCredentialsError("Пользователь не найден или неактивен")
        return user
    except (
        jwt.InvalidTokenError,
        jwt.ExpiredSignatureError,
        ValueError,
        TypeError,
        InvalidCredentialsError,
    ) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Не удалось проверить учетные данные",
            headers={"WWW-Authenticate": "Bearer"},
        ) from e
