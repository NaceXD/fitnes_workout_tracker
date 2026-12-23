from uuid import UUID, uuid4

import pytest
import pytest_asyncio
from fakeredis.aioredis import FakeRedis
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import settings
from app.database import Base, get_session
from app.infrastructure.redis import get_redis, get_redis_health
from app.main import app
from tests.fakes import (
    FakeBruteForceProtector,
    FakeCache,
    FakeExerciseRepository,
    FakePasswordHasher,
    FakeRateLimiter,
    FakeReportRepository,
    FakeTokenProvider,
    FakeUserRepository,
    FakeWorkoutRepository,
)

ADMIN_DB_URL = settings.database_url.set(database="postgres")
TEST_DB_URL = settings.database_url.set(database="fitness_test")


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_database():
    admin_engine = create_async_engine(ADMIN_DB_URL, isolation_level="AUTOCOMMIT")
    async with admin_engine.connect() as conn:
        await conn.execute(text("DROP DATABASE IF EXISTS fitness_test WITH (FORCE)"))
        await conn.execute(text("CREATE DATABASE fitness_test"))

    await admin_engine.dispose()

    test_engine = create_async_engine(TEST_DB_URL, poolclass=NullPool)
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield test_engine

    await test_engine.dispose()

    admin_engine = create_async_engine(ADMIN_DB_URL, isolation_level="AUTOCOMMIT")
    async with admin_engine.connect() as conn:
        await conn.execute(text("DROP DATABASE IF EXISTS fitness_test WITH (FORCE)"))

    await admin_engine.dispose()


@pytest_asyncio.fixture(autouse=True)
async def clean_database(setup_test_database):
    yield

    async with setup_test_database.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(text(f'TRUNCATE TABLE "{table.name}" CASCADE'))


@pytest_asyncio.fixture
async def client(setup_test_database, fake_redis):
    TestSessionFactory = async_sessionmaker(bind=setup_test_database, expire_on_commit=False)

    async def override_get_session():
        async with TestSessionFactory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_redis] = lambda: fake_redis
    app.dependency_overrides[get_redis_health] = lambda: fake_redis
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def fake_user_repo():
    return FakeUserRepository()


@pytest.fixture
def fake_hasher():
    return FakePasswordHasher()


@pytest.fixture
def fake_token_provider():
    return FakeTokenProvider()


@pytest_asyncio.fixture
async def test_exercise_id(setup_test_database) -> UUID:
    exercise_id = uuid4()
    async with setup_test_database.begin() as conn:
        await conn.execute(
            text(
                "INSERT INTO exercises (id, name, muscle_group) VALUES (:id, 'Жим лежа', 'Грудь')"
            ),
            {"id": exercise_id},
        )
    return exercise_id


@pytest_asyncio.fixture
async def auth_token(client) -> str:
    await client.post(
        url="/auth/register", json={"email": "user@test.com", "password": "TestP@ss123"}
    )
    response = await client.post(
        url="/auth/login", data={"username": "user@test.com", "password": "TestP@ss123"}
    )
    return response.json()["access_token"]


@pytest_asyncio.fixture
async def second_user_token(client) -> str:
    await client.post(
        url="/auth/register", json={"email": "user2@test.com", "password": "TestP@ss123"}
    )
    response = await client.post(
        url="/auth/login", data={"username": "user2@test.com", "password": "TestP@ss123"}
    )
    return response.json()["access_token"]


@pytest.fixture
def fake_workout_repo():
    return FakeWorkoutRepository()


@pytest.fixture
def fake_exercise_repo():
    return FakeExerciseRepository()


@pytest.fixture
def fake_report_repo():
    return FakeReportRepository()


@pytest_asyncio.fixture
async def fake_redis():
    redis = FakeRedis(decode_responses=True)
    yield redis
    await redis.aclose()


@pytest.fixture
def fake_rate_limiter():
    return FakeRateLimiter()


@pytest.fixture
def fake_brute_force():
    return FakeBruteForceProtector()


@pytest.fixture
def fake_cache():
    return FakeCache()
