import pytest

from app.application.exceptions import EmailAlreadyExistsError
from app.application.services import UserService


async def test_register_success(fake_user_repo, fake_hasher):
    service = UserService(repo=fake_user_repo, hasher=fake_hasher)

    user = await service.register(email="test@test.com", password="123")

    assert user.email == "test@test.com"
    assert user.hashed_password == "fake_hash_123"
    assert "test@test.com" in fake_user_repo.users


async def test_register_email_exist(fake_user_repo, fake_hasher):
    service = UserService(repo=fake_user_repo, hasher=fake_hasher)

    await service.register(email="test@test.com", password="123")

    with pytest.raises(EmailAlreadyExistsError):
        await service.register(email="test@test.com", password="456")
