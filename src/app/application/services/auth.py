from app.application.exceptions import InvalidCredentialsError
from app.domain.ports import PasswordHasher, TokenProvider, UserRepository


class AuthService:
    def __init__(self, repo: UserRepository, hasher: PasswordHasher, token_provider: TokenProvider):
        self._repo = repo
        self._hasher = hasher
        self._token_provider = token_provider

    async def login(self, email: str, password: str) -> str:
        user = await self._repo.get_by_email(email=email)

        if not user or not user.is_active:
            raise InvalidCredentialsError("Неверный логин или пароль")

        is_valid = self._hasher.verify(
            plain_password=password, hashed_password=user.hashed_password
        )
        if not is_valid:
            raise InvalidCredentialsError("Неверный логин или пароль")

        return self._token_provider.create_access_token(user_id=user.id)
