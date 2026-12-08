from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

ALLOWED_SPECIAL_CHARS = set("!@#$%^&*()_+-=[]{};:,.<>?")


class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128, description="Пароль от 8 до 128 символов")

    @field_validator("password")
    @classmethod
    def validate_password_complexity(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Пароль должен содержать хотя бы одну заглавную букву")
        if not any(c.islower() for c in v):
            raise ValueError("Пароль должен содержать хотя бы одну строчную букву")
        if not any(c.isdigit() for c in v):
            raise ValueError("Пароль должен содержать хотя бы одну цифру")

        if not any(c in ALLOWED_SPECIAL_CHARS for c in v):
            raise ValueError(
                f"Пароль должен содержать хотя бы один спецсимвол из списка: "
                f"{''.join(ALLOWED_SPECIAL_CHARS)}"
            )

        for char in v:
            if not (char.isalnum() or char in ALLOWED_SPECIAL_CHARS):
                raise ValueError(f"Спецсимвол '{char}' не разрешён в пароле")

        return v


class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
