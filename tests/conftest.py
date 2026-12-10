import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import settings
from app.database import Base, get_session
from app.main import app
from tests.fakes import FakePasswordHasher, FakeTokenProvider, FakeUserRepository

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
async def client(setup_test_database):
    TestSessionFactory = async_sessionmaker(bind=setup_test_database, expire_on_commit=False)

    async def override_get_session():
        async with TestSessionFactory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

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
