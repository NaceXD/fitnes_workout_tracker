from pwdlib import PasswordHash


class Argon2PasswordHasher:
    def __init__(self) -> None:
        self._hasher = PasswordHash.recommended()

    def hash(self, password: str) -> str:
        return self._hasher.hash(password=password)

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        return self._hasher.verify(password=plain_password, hash=hashed_password)
