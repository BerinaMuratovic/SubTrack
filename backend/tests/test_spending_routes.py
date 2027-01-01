"""Tests the spending endpoint without PostgreSQL (V6 and V7).

tests/database/test_spending_requests.py tests it together with the database.
"""

from decimal import Decimal
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app import dependencies
from app.services import spending
from app.services.auth import Account
from app.services.spending import CategoryTotal, Spending, Total

ACCOUNT = Account(7, "ana@example.com")
COOKIE = {"Cookie": "subtrack_session=test-token"}
AMOUNTS = Decimal("0.00"), Decimal("5199999999480.00")
AMOUNTS_IN_JSON = {"monthly": "0.00", "yearly": "5199999999480.00"}


@pytest.fixture
def find_account(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Log in a user."""
    find_account = MagicMock(return_value=ACCOUNT)
    monkeypatch.setattr(dependencies, "find_account", find_account)
    return find_account


@pytest.fixture
def service(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    service = MagicMock(
        return_value=Spending(
            active_subscriptions=2,
            totals=[Total("EUR", *AMOUNTS)],
            categories=[
                CategoryTotal(1, "Music", "EUR", *AMOUNTS),
                CategoryTotal(None, None, "EUR", *AMOUNTS),
            ],
        )
    )
    monkeypatch.setattr(spending, "read_spending", service)
    return service


def test_amounts_are_text_with_two_decimals(
    client: TestClient, engine: MagicMock, find_account: MagicMock, service: MagicMock
) -> None:
    response = client.get("/spending", headers=COOKIE)

    assert response.status_code == 200
    assert response.json() == {
        "active_subscriptions": 2,
        "totals": [{"currency": "EUR"} | AMOUNTS_IN_JSON],
        "categories": [
            {"category_id": 1, "category_name": "Music", "currency": "EUR"}
            | AMOUNTS_IN_JSON,
            {"category_id": None, "category_name": None, "currency": "EUR"}
            | AMOUNTS_IN_JSON,
        ],
    }
    assert response.headers["cache-control"] == "no-store"
    # The user always comes from the session.
    service.assert_called_once_with(engine, ACCOUNT.id)


def test_login_is_required(
    client: TestClient, find_account: MagicMock, service: MagicMock
) -> None:
    find_account.return_value = None

    response = client.get("/spending", headers=COOKIE)

    assert response.status_code == 401
    service.assert_not_called()


def test_unavailable_database_reveals_nothing(
    client: TestClient, engine: MagicMock, find_account: MagicMock
) -> None:
    # The real service runs here. Only its connection fails.
    engine.connect.side_effect = OperationalError("", {}, Exception("private-details"))

    response = client.get("/spending", headers=COOKIE)

    assert response.status_code == 503
    assert response.json() == {"detail": "The database is unavailable."}
