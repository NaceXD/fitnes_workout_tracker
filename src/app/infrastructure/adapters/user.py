from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import User
from app.exceptions import EmailAlreadyExistsError
from app.infrastructure.models import UserORM


class UserPostgresAdapter:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self._session.get(UserORM, user_id)
        return self._to_domain(orm=result) if result else None

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(UserORM).where(UserORM.email == email)
        query = await self._session.execute(stmt)
        result = query.scalar_one_or_none()
        return self._to_domain(orm=result) if result else None

    async def create(self, user: User) -> User:
        user_orm = UserORM(
            id=user.id,
            email=user.email,
            hashed_password=user.hashed_password,
            is_active=user.is_active,
        )
        self._session.add(user_orm)
        try:
            await self._session.commit()
        except IntegrityError as e:
            await self._session.rollback()
            if getattr(e.orig, "pgcode", None) == "23505":
                raise EmailAlreadyExistsError(email=user.email) from e
            raise
        await self._session.refresh(user_orm)
        return self._to_domain(user_orm)

    def _to_domain(self, orm: UserORM) -> User:
        return User(
            id=orm.id,
            email=orm.email,
            hashed_password=orm.hashed_password,
            is_active=orm.is_active,
            created_at=orm.created_at,
        )
