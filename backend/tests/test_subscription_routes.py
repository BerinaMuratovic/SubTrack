"""Tests the subscription endpoints without PostgreSQL (V3, V5 and V7).

The services are replaced with stand-ins, so that only the work of the endpoints is
tested. tests/database/test_subscription_requests.py tests everything together.
"""

import json
from datetime import UTC, date, datetime
from decimal import Decimal
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app import dependencies
from app.services import subscriptions
from app.services.auth import Account
from app.services.categories import CategoryNotFoundError
from app.services.subscriptions import (
    RenewalDateMissingError,
    SubscriptionData,
    SubscriptionNotFoundError,
)

ACCOUNT = Account(7, "ana@example.com")
TODAY = date(2027, 3, 10)
HEADERS = {
    "Cookie": "subtrack_session=test-token",
    "Content-Type": "application/json",
}
CURRENCIES = "EUR USD GBP CHF BAM RSD SEK NOK DKK PLN CZK HUF CAD AUD".split()

# The smallest valid input, and what the service receives for it.
INPUT = {
    "service_name": "Netflix",
    "price": "12.5",
    "currency": "EUR",
    "billing_cycle": "monthly",
    "renewal_date": "2027-01-31",
}
VALUES = {
    "service_name": "Netflix",
    "category_id": None,
    "price": Decimal("12.50"),
    "currency": "EUR",
    "billing_cycle": "monthly",
    "renewal_date": date(2027, 1, 31),
    "status": "active",
    "notes": None,
}
SAVED_AT = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)
NETFLIX = SubscriptionData(
    id=3,
    monthly_cost=Decimal("12.50"),
    yearly_cost=Decimal("150.00"),
    next_renewal_date=date(2027, 3, 31),
    created_at=SAVED_AT,
    updated_at=SAVED_AT,
    **VALUES,
)
ANSWER = {
    "id": 3,
    "service_name": "Netflix",
    "category_id": None,
    "price": "12.50",
    "monthly_cost": "12.50",
    "yearly_cost": "150.00",
    "currency": "EUR",
    "billing_cycle": "monthly",
    "renewal_date": "2027-01-31",
    "next_renewal_date": "2027-03-31",
    "status": "active",
    "notes": None,
    "created_at": "2027-01-01T12:00:00Z",
    "updated_at": "2027-01-01T12:00:00Z",
}

ENDPOINTS = {
    "list": ("GET", "/subscriptions", "list_subscriptions"),
    "create": ("POST", "/subscriptions", "create_subscription"),
    "read": ("GET", "/subscriptions/3", "find_subscription"),
    "change": ("PATCH", "/subscriptions/3", "change_subscription"),
    "delete": ("DELETE", "/subscriptions/3", "delete_subscription"),
}
all_endpoints = pytest.mark.parametrize("endpoint", ENDPOINTS)
both_inputs = pytest.mark.parametrize("endpoint", ["create", "change"])


@pytest.fixture
def services(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Log in a user, fix the date and replace the services."""
    monkeypatch.setattr(dependencies, "find_account", MagicMock(return_value=ACCOUNT))
    client.app.dependency_overrides[dependencies.get_today] = lambda: TODAY
    services = SimpleNamespace(
        list_subscriptions=MagicMock(return_value=[NETFLIX]),
        create_subscription=MagicMock(return_value=NETFLIX),
        find_subscription=MagicMock(return_value=NETFLIX),
        change_subscription=MagicMock(return_value=NETFLIX),
        delete_subscription=MagicMock(return_value=None),
    )
    for name, service in vars(services).items():
        monkeypatch.setattr(subscriptions, name, service)
    return services


def send(client: TestClient, endpoint: str, body: Any = None, **headers: str) -> Any:
    """Send a request as the logged-in user."""
    method, path, _ = ENDPOINTS[endpoint]
    return client.request(
        method,
        path,
        content=None if body is None else json.dumps(body),
        headers=HEADERS | headers,
    )


def body_with(endpoint: str, **fields: Any) -> dict[str, Any]:
    """Return valid input with these fields. A change contains nothing else."""
    return (INPUT if endpoint == "create" else {}) | fields


def read_passed_on(services: SimpleNamespace, endpoint: str) -> dict[str, Any]:
    """Return the values or changes that the service received."""
    return getattr(services, ENDPOINTS[endpoint][2]).call_args.args[-2]


# ---------- Successful requests ----------


@pytest.mark.parametrize(
    ("endpoint", "body", "arguments", "status", "answer"),
    [
        ("list", None, (TODAY,), 200, [ANSWER]),
        ("create", INPUT, (VALUES, TODAY), 201, ANSWER),
        ("read", None, (3, TODAY), 200, ANSWER),
        ("change", {"price": "9"}, (3, {"price": Decimal(9)}, TODAY), 200, ANSWER),
        ("change", {}, (3, {}, TODAY), 200, ANSWER),
        ("delete", None, (3,), 204, None),
    ],
    ids=["list", "create", "read", "change", "change-nothing", "delete"],
)
def test_successful_request(
    endpoint: str,
    body: Any,
    arguments: tuple[Any, ...],
    status: int,
    answer: Any,
    client: TestClient,
    services: SimpleNamespace,
) -> None:
    response = send(client, endpoint, body)

    assert response.status_code == status
    assert (response.json() if response.content else None) == answer
    assert response.headers["cache-control"] == "no-store"
    # The user always comes from the session.
    service = getattr(services, ENDPOINTS[endpoint][2])
    assert service.call_args.args[1:] == (ACCOUNT.id, *arguments)


# ---------- Input ----------


@pytest.mark.parametrize(
    ("field", "value", "saved"),
    [
        ("service_name", "x", "x"),
        ("service_name", " " + "x" * 100 + " ", "x" * 100),
        ("category_id", 1, 1),
        ("category_id", 2**63 - 1, 2**63 - 1),
        ("category_id", None, None),
        ("price", "0", Decimal("0.00")),
        ("price", "99999999.99", Decimal("99999999.99")),
        ("renewal_date", "2000-01-01", date(2000, 1, 1)),
        ("renewal_date", "2100-12-31", date(2100, 12, 31)),
        ("renewal_date", "2028-02-29", date(2028, 2, 29)),
        ("renewal_date", None, None),
        ("notes", "x" * 2000, "x" * 2000),
        ("notes", " two\n\tlines ", " two\n\tlines "),
        ("notes", "", None),
        ("notes", " \n ", None),
        ("notes", None, None),
        *[("currency", currency, currency) for currency in CURRENCIES],
        *[
            ("billing_cycle", cycle, cycle)
            for cycle in ("weekly", "monthly", "quarterly", "yearly")
        ],
        *[("status", status, status) for status in ("active", "paused", "cancelled")],
    ],
)
@both_inputs
def test_valid_value(
    endpoint: str,
    field: str,
    value: Any,
    saved: Any,
    client: TestClient,
    services: SimpleNamespace,
) -> None:
    assert send(client, endpoint, body_with(endpoint, **{field: value})).is_success

    expected = (VALUES if endpoint == "create" else {}) | {field: saved}
    assert read_passed_on(services, endpoint) == expected


@pytest.mark.parametrize(
    ("field", "value"),
    [
        *[
            ("service_name", value)
            for value in ("", "  ", "x" * 101, "two\nlines", "zero\x00", "\ud800", 5)
        ],
        *[("category_id", value) for value in (0, -1, 2**63, "1", 1.0, True)],
        *[
            ("price", value)
            for value in (
                *("-1", "9.999", "100000000", "1e2", "NaN", "Infinity", "+1", "1,50"),
                *("", " 1", "1.", ".5", "1\n", "\u0661", 12.99, 12, True),
            )
        ],
        *[("currency", value) for value in ("ABC", "eur", "EU", "", 5)],
        *[("billing_cycle", value) for value in ("daily", "Monthly", "", 5)],
        *[("status", value) for value in ("deleted", "Active", "", 5)],
        *[
            ("renewal_date", value)
            for value in (
                *("1999-12-31", "2101-01-01", "0227-01-31", "2027-02-29", "2027-13-01"),
                *("31.01.2027", "2027-1-31", "2027-01-31T00:00:00", "", 1801353600),
            )
        ],
        *[("notes", value) for value in ("x" * 2001, "zero\x00", "a \ud800", 5)],
        # These fields cannot be emptied.
        *[
            (field, None)
            for field in (
                *("service_name", "price", "currency"),
                *("billing_cycle", "status"),
            )
        ],
        # Unknown fields, including the calculated values.
        ("next_renewal_date", "2027-03-31"),
        ("monthly_cost", "12.50"),
        ("yearly_cost", "150.00"),
        ("user_id", 8),
        ("id", 8),
    ],
)
@both_inputs
def test_invalid_value_is_refused(
    endpoint: str, field: str, value: Any, client: TestClient, services: SimpleNamespace
) -> None:
    response = send(client, endpoint, body_with(endpoint, **{field: value}))

    assert response.status_code == 422
    assert field in response.json()["detail"][0]["loc"]
    getattr(services, ENDPOINTS[endpoint][2]).assert_not_called()


@pytest.mark.parametrize(
    "field", ["service_name", "price", "currency", "billing_cycle"]
)
def test_required_field(
    field: str, client: TestClient, services: SimpleNamespace
) -> None:
    body = {name: value for name, value in INPUT.items() if name != field}

    assert send(client, "create", body).status_code == 422
    services.create_subscription.assert_not_called()


@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
def test_id_in_the_address(
    method: str, client: TestClient, services: SimpleNamespace
) -> None:
    def status_for(identifier: object) -> int:
        address = f"/subscriptions/{identifier}"
        answer = client.request(method, address, content="{}", headers=HEADERS)
        return answer.status_code

    for invalid in (0, -1, "abc", "1.5", 2**63):
        assert status_for(invalid) == 422
    assert status_for(2**63 - 1) in (200, 204)


# ---------- Refused requests ----------


@pytest.mark.parametrize(
    ("error", "status", "message", "endpoints"),
    [
        (
            SubscriptionNotFoundError,
            404,
            "This subscription does not exist.",
            ["read", "change", "delete"],
        ),
        (
            CategoryNotFoundError,
            422,
            "This category does not exist.",
            ["create", "change"],
        ),
        (
            RenewalDateMissingError,
            422,
            "An active subscription needs a renewal date.",
            ["create", "change"],
        ),
    ],
)
def test_errors_of_the_service(
    error: type[Exception],
    status: int,
    message: str,
    endpoints: list[str],
    client: TestClient,
    services: SimpleNamespace,
) -> None:
    for endpoint in endpoints:
        getattr(services, ENDPOINTS[endpoint][2]).side_effect = error

        response = send(client, endpoint, body_with(endpoint))

        assert response.status_code == status
        assert response.json() == {"detail": message}


@all_endpoints
def test_login_is_required(
    endpoint: str, client: TestClient, services: SimpleNamespace
) -> None:
    dependencies.find_account.return_value = None

    response = send(client, endpoint, body_with(endpoint))

    assert response.status_code == 401
    getattr(services, ENDPOINTS[endpoint][2]).assert_not_called()


@pytest.mark.parametrize("endpoint", ["create", "change", "delete"])
def test_other_origin_is_refused(
    endpoint: str, client: TestClient, services: SimpleNamespace
) -> None:
    body = body_with(endpoint)

    response = send(client, endpoint, body, Origin="http://example.com")

    assert response.status_code == 403
    getattr(services, ENDPOINTS[endpoint][2]).assert_not_called()


@all_endpoints
def test_unavailable_database_reveals_nothing(
    endpoint: str,
    client: TestClient,
    engine: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The real service runs here. Only its connection fails.
    monkeypatch.setattr(dependencies, "find_account", lambda engine, token: ACCOUNT)
    engine.connect.side_effect = OperationalError("", {}, Exception("private-details"))

    # With a category, creating and changing start with a query.
    has_body = endpoint in ("create", "change")
    body = body_with(endpoint, category_id=1) if has_body else None
    response = send(client, endpoint, body)

    assert response.status_code == 503
    assert response.json() == {"detail": "The database is unavailable."}


def test_today_is_the_date_in_utc(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = MagicMock()
    clock.now.return_value = datetime(2027, 3, 10, 23, 59, tzinfo=UTC)
    monkeypatch.setattr(dependencies, "datetime", clock)

    assert dependencies.get_today() == TODAY
    clock.now.assert_called_once_with(UTC)
