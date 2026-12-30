"""Tests for reading and validating the application settings."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from app.config import ENV_FILE, Settings
from app.main import create_app
from tests.conftest import TEST_ENVIRONMENT


def test_settings_are_read_from_environment_variables() -> None:
    settings = Settings()

    assert settings.postgres_user == "test-user"
    assert settings.postgres_password.get_secret_value() == "test-password"
    assert settings.postgres_db == "test-db"
    assert settings.postgres_host == "127.0.0.1"
    assert settings.postgres_port == 5432
    assert settings.cors_origins == ["http://localhost:5173"]


@pytest.mark.parametrize("name", TEST_ENVIRONMENT)
def test_missing_variable_is_named_without_revealing_password(
    name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv(name)

    with pytest.raises(ValidationError) as error:
        Settings()

    message = str(error.value)
    assert name.lower() in message
    assert "Field required" in message
    assert "test-password" not in message


def test_empty_password_counts_as_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("POSTGRES_PASSWORD", "")

    with pytest.raises(ValidationError, match="postgres_password"):
        Settings()


@pytest.mark.parametrize("port", ["not-a-number", "0", "65536"])
def test_invalid_port_is_rejected(port: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("POSTGRES_PORT", port)

    with pytest.raises(ValidationError, match="postgres_port"):
        Settings()


@pytest.mark.parametrize(("value", "expected"), [("true", True), ("false", False)])
def test_cookie_setting_is_read(
    value: str, expected: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("SESSION_COOKIE_SECURE", value)

    assert Settings().session_cookie_secure is expected


def test_invalid_cookie_setting_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "maybe")

    with pytest.raises(ValidationError, match="session_cookie_secure") as error:
        Settings()

    assert "maybe" not in str(error.value)


def test_password_is_hidden_when_settings_are_printed() -> None:
    assert "test-password" not in repr(Settings())


def test_env_file_is_in_repository_root() -> None:
    repository_root = Path(__file__).resolve().parents[2]

    assert ENV_FILE == repository_root / ".env"


def test_application_does_not_start_when_a_variable_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("POSTGRES_PASSWORD")

    with pytest.raises(ValidationError, match="postgres_password"):
        create_app()


def test_application_is_created_with_valid_settings() -> None:
    assert create_app(Settings()).title == "SubTrack API"
