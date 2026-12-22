from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class BlockStatus:
    blocked: bool
    blocked_until: datetime | None = None


class BruteForceProtector(Protocol):
    async def is_blocked(self, key: str) -> BlockStatus: ...
    async def register_failure(self, key: str, block_after: int, block_seconds: int) -> bool: ...
    async def reset(self, key: str) -> None: ...
