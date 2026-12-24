import os
from collections.abc import Generator

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.main import app


@pytest.fixture(scope="session")
def test_engine() -> Generator[Engine, None, None]:
    """Используем только отдельную тестовую PostgreSQL БД с миграциями."""
    raw_url = os.getenv("TEST_DATABASE_URL")
    if not raw_url:
        pytest.fail("Set TEST_DATABASE_URL (see README.md)")

    url = make_url(raw_url)
    app_url = make_url(get_settings().database_url)
    if (
        url.get_backend_name() != "postgresql"
        or not (url.database or "").endswith("_test")
        or url.database == app_url.database
    ):
        pytest.fail("Use a separate PostgreSQL database ending in _test")

    engine = create_engine(url, pool_pre_ping=True)
    try:
        # Не создаём схему из Base.metadata: проверяем именно миграции.
        expected = set(ScriptDirectory.from_config(Config("alembic.ini")).get_heads())
        with engine.connect() as conn:
            actual = set(conn.scalars(text("SELECT version_num FROM alembic_version")))
        if actual != expected:
            pytest.fail("Apply all Alembic migrations to the test database first")
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def db_session(test_engine: Engine) -> Generator[Session, None, None]:
    """Каждый тест изолирован внешней транзакцией с откатом в конце."""
    with test_engine.connect() as conn:
        transaction = conn.begin()
        session = Session(
            bind=conn,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )
        try:
            yield session
        finally:
            session.close()
            if transaction.is_active:
                transaction.rollback()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """FastAPI использует тестовую сессию вместо рабочей БД."""
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
