from app.application.exceptions import EmailAlreadyExistsError
from app.domain.entities import User
from app.domain.ports import PasswordHasher, UserRepository


class UserService:
    def __init__(self, repo: UserRepository, hasher: PasswordHasher) -> None:
        self._repo = repo
        self._hasher = hasher

    async def register(self, email: str, password: str) -> User:
        existing_user = await self._repo.get_by_email(email=email)
        if existing_user:
            raise EmailAlreadyExistsError(email=email)
        hashed_password = self._hasher.hash(password=password)
        new_user = User(email=email, hashed_password=hashed_password)
        return await self._repo.create(user=new_user)
