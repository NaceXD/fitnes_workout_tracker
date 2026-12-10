import pytest

from app.application.exceptions import InvalidCredentialsError
from app.application.services import AuthService
from app.domain.entities import User


async def test_login_success(fake_user_repo, fake_hasher, fake_token_provider):
    user = User(email="test@test.com", hashed_password="fake_hash_123", is_active=True)
    await fake_user_repo.create(user=user)
    service = AuthService(
        repo=fake_user_repo, hasher=fake_hasher, token_provider=fake_token_provider
    )

    token = await service.login(email="test@test.com", password="123")

    assert token == "fake_token"


async def test_login_user_not_found(fake_user_repo, fake_hasher, fake_token_provider):
    service = AuthService(
        repo=fake_user_repo, hasher=fake_hasher, token_provider=fake_token_provider
    )

    with pytest.raises(InvalidCredentialsError):
        await service.login(email="test@test.com", password="123")


async def test_login_inactive_user(fake_user_repo, fake_hasher, fake_token_provider):
    user = User(email="test@test.com", hashed_password="fake_hash_123", is_active=False)
    await fake_user_repo.create(user=user)

    service = AuthService(
        repo=fake_user_repo, hasher=fake_hasher, token_provider=fake_token_provider
    )

    with pytest.raises(InvalidCredentialsError):
        await service.login(email="test@test.com", password="123")


async def test_login_wrong_password(fake_user_repo, fake_hasher, fake_token_provider):
    user = User(email="test@test.com", hashed_password="fake_hash_123", is_active=True)
    await fake_user_repo.create(user=user)

    service = AuthService(
        repo=fake_user_repo, hasher=fake_hasher, token_provider=fake_token_provider
    )

    with pytest.raises(InvalidCredentialsError):
        await service.login(email="test@test.com", password="wrong_password")
