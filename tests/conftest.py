import os
import sys
import asyncio
from contextlib import asynccontextmanager
import warnings
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Suppress PendingDeprecationWarning from multipart package used by starlette
warnings.filterwarnings(
    "ignore",
    message="Please use `import python_multipart` instead.",
    category=PendingDeprecationWarning,
)

# Ensure backend package is importable when running tests from repo root
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.db.base import Base
from app.db.dependencies import get_db as original_get_db
from app.db import session as db_session
from app.core.config import settings
from app.main import app


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def async_engine():
    # Use a static pool and check_same_thread to allow the in-memory SQLite
    # database to be shared across connections/sessions in tests.
    from sqlalchemy.pool import StaticPool

    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )

    async def _init():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    # Run initialization synchronously for test collection
    asyncio.run(_init())

    yield engine

    asyncio.run(engine.dispose())


@pytest.fixture
def client(async_engine):
    # Ensure test JWT secret is present
    settings.JWT_SECRET = "testsecret"

    # Provide a dependency override for get_db
    async def _get_test_db():
        async_session = sessionmaker(
            async_engine, class_=AsyncSession, expire_on_commit=False
        )
        async with async_session() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    # Ensure every endpoint uses the sqlite test DB instead of the default Postgres engine
    app.dependency_overrides[original_get_db] = _get_test_db
    app.dependency_overrides[db_session.get_db] = _get_test_db

    from fastapi.testclient import TestClient

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.pop(original_get_db, None)
