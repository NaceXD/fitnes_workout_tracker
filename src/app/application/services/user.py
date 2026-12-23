import structlog

from app.application.utils import email_hash
from app.domain.entities import User
from app.domain.ports import PasswordHasher, UserRepository
from app.exceptions import EmailAlreadyExistsError

logger = structlog.get_logger(__name__)


class UserService:
    def __init__(self, repo: UserRepository, hasher: PasswordHasher) -> None:
        self._repo = repo
        self._hasher = hasher

    async def register(self, email: str, password: str) -> User:
        existing_user = await self._repo.get_by_email(email=email)
        if existing_user:
            logger.info("register.failed", email=email_hash(email=email), reason="email_exists")
            raise EmailAlreadyExistsError(email=email)
        hashed_password = self._hasher.hash(password=password)
        new_user = User(email=email, hashed_password=hashed_password)
        created = await self._repo.create(user=new_user)
        logger.info("register.success", user_id=str(created.id), email=email_hash(email=email))
        return created
