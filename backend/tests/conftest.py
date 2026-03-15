import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from src.infrastructure.database.models import Base
from src.infrastructure.repositories.user_repository_impl import SQLUserRepository
from src.infrastructure.repositories.equipment_repository_impl import SQLEquipmentRepository
from src.infrastructure.repositories.audit_log_repository_impl import SQLAuditLogRepository

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def session():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as s:
        yield s
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
def user_repo(session):
    return SQLUserRepository(session)


@pytest_asyncio.fixture
def equipment_repo(session):
    return SQLEquipmentRepository(session)


@pytest_asyncio.fixture
def audit_repo(session):
    return SQLAuditLogRepository(session)
