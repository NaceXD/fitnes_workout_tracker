from uuid import UUID

from app.domain.entities.user import User


class FakeUserRepository:
    def __init__(self):
        self.users = {}

    async def get_by_email(self, email: str):
        return self.users.get(email)

    async def get_by_id(self, user_id: UUID):
        for user in self.users.values():
            if user.id == user_id:
                return user
        return None

    async def create(self, user: User):
        self.users[user.email] = user
        return user


class FakePasswordHasher:
    def hash(self, password: str):
        return f"fake_hash_{password}"

    def verify(self, plain_password: str, hashed_password: str):
        return f"fake_hash_{plain_password}" == hashed_password


class FakeTokenProvider:
    def create_access_token(self, user_id: UUID):
        return "fake_token"

    def decode_token(self, token: str):
        return {}
