"""Tests for the health endpoint and the database check behind it."""

from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.services.health import is_database_available

AVAILABLE = {"status": "ok", "database": "ok"}
UNAVAILABLE = {"status": "error", "database": "unavailable"}

# A database error whose message contains details that must stay private.
CONNECTION_STRING = "postgresql://test-user:test-password@127.0.0.1:5432/test-db"
DATABASE_ERROR = OperationalError("SELECT 1", {}, Exception(f"cannot reach {CONNECTION_STRING}"))


def test_health_returns_200_when_database_is_available(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == AVAILABLE


def test_health_returns_503_when_database_is_unavailable(
    client: TestClient, engine: MagicMock
) -> None:
    engine.connect.side_effect = DATABASE_ERROR

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == UNAVAILABLE


def test_health_checks_the_database_on_every_request(
    client: TestClient, engine: MagicMock
) -> None:
    # The first connection attempt fails and the second succeeds.
    engine.connect.side_effect = [DATABASE_ERROR, MagicMock()]

    assert client.get("/health").status_code == 503
    assert client.get("/health").status_code == 200


def test_database_check_succeeds_when_query_runs(engine: MagicMock) -> None:
    connection = engine.connect.return_value.__enter__.return_value

    assert is_database_available(engine) is True

    connection.execute.assert_called_once()
    assert str(connection.execute.call_args.args[0]) == "SELECT 1"


def test_database_check_fails_when_query_fails(engine: MagicMock) -> None:
    connection = engine.connect.return_value.__enter__.return_value
    connection.execute.side_effect = DATABASE_ERROR

    assert is_database_available(engine) is False


def test_database_error_details_stay_private(
    client: TestClient, engine: MagicMock, caplog: pytest.LogCaptureFixture
) -> None:
    engine.connect.side_effect = DATABASE_ERROR

    response = client.get("/health")

    # The failure is logged, but only by its type.
    assert "OperationalError" in caplog.text
    for output in (response.text, caplog.text):
        assert "test-password" not in output
        assert "postgresql://" not in output


def test_configured_frontend_origin_is_allowed(client: TestClient) -> None:
    response = client.get("/health", headers={"Origin": "http://localhost:5173"})

    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_unknown_origin_is_not_allowed(client: TestClient) -> None:
    response = client.get("/health", headers={"Origin": "http://example.com"})

    assert "access-control-allow-origin" not in response.headers
