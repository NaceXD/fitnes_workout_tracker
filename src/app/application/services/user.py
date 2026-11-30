from app.application.exceptions import EmailAlreadyExistsError
from app.domain.entities import User
from app.domain.ports import UserRepository


class UserService:
    def __init__(self, repo: UserRepository) -> None:
        self._repo = repo

    async def register(self, email: str, password: str) -> User:
        existing_user = await self._repo.get_by_email(email=email)
        if existing_user:
            raise EmailAlreadyExistsError(email=email)
        # TODO: Сделать хэширование пароля
        hashed_password = f"hash_{password}"
        new_user = User(email=email, hashed_password=hashed_password)
        return await self._repo.create(user=new_user)
