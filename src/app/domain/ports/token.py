from typing import Protocol
from uuid import UUID


class TokenProvider(Protocol):
    def create_access_token(self, user_id: UUID) -> str: ...
    def decode_token(self, token: str) -> dict: ...
