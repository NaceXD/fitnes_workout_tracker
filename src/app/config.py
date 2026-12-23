from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "postgres"
    db_password: SecretStr
    db_name: str = "fitnessdb"

    jwt_secret: SecretStr
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    rate_limit_default: str = "100/minute"

    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0

    login_ip_limit: int = 20
    login_email_limit: int = 10
    login_window_seconds: int = 60
    brute_force_max_failures: int = 10
    brute_force_block_seconds: int = 900

    environment: Literal["dev", "prod"] = "dev"

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+asyncpg",
            username=self.db_user,
            password=self.db_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


settings = Settings()  # type: ignore
