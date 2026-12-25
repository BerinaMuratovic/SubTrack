"""Shared test setup. pytest loads this file automatically."""

import pytest

from app.config import Settings

TEST_ENVIRONMENT = {
    "POSTGRES_USER": "test-user",
    "POSTGRES_PASSWORD": "test-password",
    "POSTGRES_DB": "test-db",
    "POSTGRES_HOST": "127.0.0.1",
    "POSTGRES_PORT": "5432",
    "CORS_ORIGINS": '["http://localhost:5173"]',
}


@pytest.fixture(autouse=True)
def test_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Give every test the same settings and never read the real .env file."""
    monkeypatch.setitem(Settings.model_config, "env_file", None)
    for name, value in TEST_ENVIRONMENT.items():
        monkeypatch.setenv(name, value)
