"""Pytest fixtures for database, async client, and authenticated roles."""
import asyncio
from datetime import datetime, timezone
from typing import AsyncGenerator
import uuid
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings
from app.core.database import Base, get_db
from app.core.limiter import limiter
from app.core.security import create_access_token
from app.core.seed import seed_data
from app.main import app
from app.models.users import RoleEnum, User

# Disable rate limiting during automated test suite runs
limiter.enabled = False

# Dedicated in-memory async SQLite engine for tests
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    future=True,
)
TestingSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


@pytest_asyncio.fixture(autouse=True)
async def init_test_db():
    """Create all database schema tables for tests."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with TestingSessionLocal() as session:
        await seed_data(session)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide a transactional database session for each test."""
    async with TestingSessionLocal() as session:
        try:
            yield session
        finally:
            await session.rollback()
            await session.close()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Provide an HTTPX AsyncClient with get_db dependency overridden."""
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
    app.dependency_overrides.clear()


async def create_user_helper(
    db: AsyncSession,
    role: str,
    phone: str,
    is_verified: bool = True,
    is_banned: bool = False,
    ban_reason: str = None,
) -> User:
    """Helper to persist a user account with a given role."""
    user = User(
        id=uuid.uuid4(),
        phone=phone,
        email=f"{role}_{phone}@elminya.gov.eg",
        name_ar=f"مستخدم {role}",
        name_en=f"User {role}",
        role=role,
        is_verified=is_verified,
        is_banned=is_banned,
        ban_reason=ban_reason,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@pytest_asyncio.fixture
async def citizen_user(db_session: AsyncSession) -> User:
    return await create_user_helper(db_session, RoleEnum.CITIZEN.value, "+201000000001")


@pytest_asyncio.fixture
async def field_tech_user(db_session: AsyncSession) -> User:
    return await create_user_helper(db_session, RoleEnum.FIELD_TECH.value, "+201000000002")


@pytest_asyncio.fixture
async def officer_user(db_session: AsyncSession) -> User:
    return await create_user_helper(db_session, RoleEnum.AUTHORITY_OFFICER.value, "+201000000003")


@pytest_asyncio.fixture
async def supervisor_user(db_session: AsyncSession) -> User:
    return await create_user_helper(db_session, RoleEnum.SUPERVISOR.value, "+201000000004")


@pytest_asyncio.fixture
async def moderator_user(db_session: AsyncSession) -> User:
    return await create_user_helper(db_session, RoleEnum.MODERATOR.value, "+201000000005")


@pytest_asyncio.fixture
async def admin_user(db_session: AsyncSession) -> User:
    return await create_user_helper(db_session, RoleEnum.SUPER_ADMIN.value, "+201000000006")


@pytest_asyncio.fixture
async def banned_user(db_session: AsyncSession) -> User:
    return await create_user_helper(
        db_session,
        RoleEnum.CITIZEN.value,
        "+201000000099",
        is_banned=True,
        ban_reason="Violation of terms",
    )


@pytest.fixture
def make_auth_headers():
    """Helper factory generating Authorization Bearer header for a given user."""
    def _make(user: User) -> dict:
        token = create_access_token(subject=str(user.id), role=user.role)
        return {"Authorization": f"Bearer {token}"}
    return _make


@pytest.fixture
def citizen_headers(citizen_user: User, make_auth_headers) -> dict:
    return make_auth_headers(citizen_user)


@pytest.fixture
def field_tech_headers(field_tech_user: User, make_auth_headers) -> dict:
    return make_auth_headers(field_tech_user)


@pytest.fixture
def officer_headers(officer_user: User, make_auth_headers) -> dict:
    return make_auth_headers(officer_user)


@pytest.fixture
def supervisor_headers(supervisor_user: User, make_auth_headers) -> dict:
    return make_auth_headers(supervisor_user)


@pytest.fixture
def moderator_headers(moderator_user: User, make_auth_headers) -> dict:
    return make_auth_headers(moderator_user)


@pytest.fixture
def admin_headers(admin_user: User, make_auth_headers) -> dict:
    return make_auth_headers(admin_user)
