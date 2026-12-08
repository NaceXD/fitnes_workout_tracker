from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt

from app.config import settings


class JwtTokenProvider:
    def create_access_token(self, user_id: UUID) -> str:
        payload = {
            "sub": str(user_id),
            "exp": datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes),
        }

        return jwt.encode(
            payload=payload,
            key=settings.jwt_secret.get_secret_value(),
            algorithm=settings.jwt_algorithm,
        )

    def decode_token(self, token: str) -> dict:
        return jwt.decode(
            token, key=settings.jwt_secret.get_secret_value(), algorithms=[settings.jwt_algorithm]
        )
