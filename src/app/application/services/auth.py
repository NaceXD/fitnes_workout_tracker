from dataclasses import dataclass

import structlog

from app.application.utils import email_hash
from app.domain.ports import (
    BruteForceProtector,
    PasswordHasher,
    RateLimiter,
    TokenProvider,
    UserRepository,
)
from app.exceptions import AccountBlockedError, InvalidCredentialsError, TooManyRequestsError

logger = structlog.get_logger(__name__)


@dataclass(frozen=True)
class AuthLimits:
    login_ip_limit: int = 20
    login_email_limit: int = 10
    login_window_seconds: int = 60
    brute_force_max_failures: int = 10
    brute_force_block_seconds: int = 900


class AuthService:
    def __init__(
        self,
        repo: UserRepository,
        hasher: PasswordHasher,
        token_provider: TokenProvider,
        rate_limiter: RateLimiter,
        brute_force: BruteForceProtector,
        limits: AuthLimits | None = None,
    ) -> None:
        self._repo = repo
        self._hasher = hasher
        self._token_provider = token_provider
        self._rate_limiter = rate_limiter
        self._brute_force = brute_force
        self._limits = limits or AuthLimits()

    async def login(self, email: str, password: str, client_ip: str) -> str:
        ip_result = await self._rate_limiter.check(
            key=f"login:ip:{client_ip}",
            limit=self._limits.login_ip_limit,
            window_seconds=self._limits.login_window_seconds,
        )
        if not ip_result.allowed:
            logger.warning("login.rate_limited", scope="ip")
            raise TooManyRequestsError(
                key=f"login:ip:{client_ip}", retry_after=ip_result.retry_after
            )
        email_result = await self._rate_limiter.check(
            key=f"login:email:{email}",
            limit=self._limits.login_email_limit,
            window_seconds=self._limits.login_window_seconds,
        )
        if not email_result.allowed:
            logger.warning("login.rate_limited", scope="email", email=email_hash(email=email))
            raise TooManyRequestsError(
                key=f"login:email:{email}", retry_after=email_result.retry_after
            )

        block_status = await self._brute_force.is_blocked(key=f"login:email:{email}")
        if block_status.blocked:
            logger.warning("login.account_blocked", email=email_hash(email=email))
            raise AccountBlockedError(email=email, blocked_until=block_status.blocked_until)

        user = await self._repo.get_by_email(email=email)

        if not user or not user.is_active:
            logger.info(
                "login.failed",
                email=email_hash(email=email),
                reason="user_not_found_or_inactive",
            )
            await self._brute_force.register_failure(
                key=f"login:email:{email}",
                block_after=self._limits.brute_force_max_failures,
                block_seconds=self._limits.brute_force_block_seconds,
            )
            raise InvalidCredentialsError("Неверный логин или пароль")

        is_valid = self._hasher.verify(
            plain_password=password, hashed_password=user.hashed_password
        )
        if not is_valid:
            logger.info(
                "login.failed",
                email=email_hash(email=email),
                reason="wrong_password",
            )
            await self._brute_force.register_failure(
                key=f"login:email:{email}",
                block_after=self._limits.brute_force_max_failures,
                block_seconds=self._limits.brute_force_block_seconds,
            )
            raise InvalidCredentialsError("Неверный логин или пароль")
        await self._brute_force.reset(key=f"login:email:{email}")
        logger.info("login.success", user_id=str(user.id))
        return self._token_provider.create_access_token(user_id=user.id)
