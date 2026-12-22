import pytest

from app.application.services import AuthService
from app.domain.entities import User
from app.domain.ports import BlockStatus, RateLimitResult
from app.exceptions import AccountBlockedError, InvalidCredentialsError, TooManyRequestsError


async def test_login_success(
    fake_user_repo, fake_hasher, fake_token_provider, fake_rate_limiter, fake_brute_force
):
    user = User(email="test@test.com", hashed_password="fake_hash_123", is_active=True)
    await fake_user_repo.create(user=user)
    service = AuthService(
        repo=fake_user_repo,
        hasher=fake_hasher,
        token_provider=fake_token_provider,
        rate_limiter=fake_rate_limiter,
        brute_force=fake_brute_force,
    )

    token = await service.login(email="test@test.com", password="123", client_ip="127.0.0.1")

    assert token == "fake_token"

    assert fake_brute_force.reset_calls == ["login:email:test@test.com"]


async def test_login_user_not_found(
    fake_user_repo, fake_hasher, fake_token_provider, fake_rate_limiter, fake_brute_force
):
    service = AuthService(
        repo=fake_user_repo,
        hasher=fake_hasher,
        token_provider=fake_token_provider,
        rate_limiter=fake_rate_limiter,
        brute_force=fake_brute_force,
    )

    with pytest.raises(InvalidCredentialsError):
        await service.login(email="test@test.com", password="123", client_ip="127.0.0.1")
    assert len(fake_brute_force.register_failure_calls) == 1
    assert fake_brute_force.register_failure_calls[0][0] == "login:email:test@test.com"


async def test_login_inactive_user(
    fake_user_repo, fake_hasher, fake_token_provider, fake_rate_limiter, fake_brute_force
):
    user = User(email="test@test.com", hashed_password="fake_hash_123", is_active=False)
    await fake_user_repo.create(user=user)

    service = AuthService(
        repo=fake_user_repo,
        hasher=fake_hasher,
        token_provider=fake_token_provider,
        rate_limiter=fake_rate_limiter,
        brute_force=fake_brute_force,
    )

    with pytest.raises(InvalidCredentialsError):
        await service.login(email="test@test.com", password="123", client_ip="127.0.0.1")
    assert len(fake_brute_force.register_failure_calls) == 1


async def test_login_wrong_password(
    fake_user_repo, fake_hasher, fake_token_provider, fake_rate_limiter, fake_brute_force
):
    user = User(email="test@test.com", hashed_password="fake_hash_123", is_active=True)
    await fake_user_repo.create(user=user)

    service = AuthService(
        repo=fake_user_repo,
        hasher=fake_hasher,
        token_provider=fake_token_provider,
        rate_limiter=fake_rate_limiter,
        brute_force=fake_brute_force,
    )

    with pytest.raises(InvalidCredentialsError):
        await service.login(email="test@test.com", password="wrong_password", client_ip="127.0.0.1")
    assert len(fake_brute_force.register_failure_calls) == 1


async def test_login_rate_limited_by_ip(
    fake_user_repo, fake_hasher, fake_token_provider, fake_rate_limiter, fake_brute_force
):
    fake_rate_limiter._result = RateLimitResult(allowed=False, retry_after=60)
    service = AuthService(
        repo=fake_user_repo,
        hasher=fake_hasher,
        token_provider=fake_token_provider,
        rate_limiter=fake_rate_limiter,
        brute_force=fake_brute_force,
    )

    with pytest.raises(TooManyRequestsError) as exc_info:
        await service.login(email="x@x.com", password="p", client_ip="127.0.0.1")

    assert exc_info.value.retry_after == 60
    assert fake_rate_limiter.calls[0][0] == "login:ip:127.0.0.1"


async def test_login_blocked_by_brute_force(
    fake_user_repo, fake_hasher, fake_token_provider, fake_rate_limiter, fake_brute_force
):
    fake_brute_force._block_status = BlockStatus(blocked=True)
    service = AuthService(
        repo=fake_user_repo,
        hasher=fake_hasher,
        token_provider=fake_token_provider,
        rate_limiter=fake_rate_limiter,
        brute_force=fake_brute_force,
    )

    with pytest.raises(AccountBlockedError):
        await service.login(email="x@x.com", password="p", client_ip="127.0.0.1")
