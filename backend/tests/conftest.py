"""Shared test setup. pytest loads this file automatically."""

from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from app import main
from app.config import Settings

# Lets a test start a small pytest session and check its output.
pytest_plugins = ["pytester"]

TEST_ENVIRONMENT = {
    "POSTGRES_USER": "test-user",
    "POSTGRES_PASSWORD": "test-password",
    "POSTGRES_DB": "test-db",
    "POSTGRES_HOST": "127.0.0.1",
    "POSTGRES_PORT": "5432",
    "CORS_ORIGINS": '["http://localhost:5173"]',
    "SESSION_COOKIE_SECURE": "false",
}


@pytest.fixture(autouse=True)
def test_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Give every test the same settings and never read the real .env file."""
    monkeypatch.setitem(Settings.model_config, "env_file", None)
    for name, value in TEST_ENVIRONMENT.items():
        monkeypatch.setenv(name, value)


@pytest.fixture
def engine() -> MagicMock:
    """Stand in for the database engine. Connecting succeeds by default."""
    return MagicMock(spec=Engine)


@pytest.fixture
def client(engine: MagicMock, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Send requests to an application that uses the mocked engine."""
    monkeypatch.setattr(main, "create_database_engine", lambda settings: engine)
    return TestClient(main.create_app())
