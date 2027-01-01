"""Tests the category endpoints without PostgreSQL (V3, V4 and V7).

The services are replaced with stand-ins, so that only the work of the endpoints is
tested. tests/database/test_category_requests.py tests everything together.
"""

import json
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app import dependencies
from app.services import categories
from app.services.auth import Account
from app.services.categories import (
    CategoryData,
    CategoryNameExistsError,
    CategoryNotFoundError,
)

USER_ID = 7
MUSIC = CategoryData(3, "Music")
COOKIE = {"Cookie": "subtrack_session=test-token"}
MAX_ID = 9223372036854775807

ALL_ENDPOINTS = [
    ("GET", "/categories", "list_categories"),
    ("POST", "/categories", "create_category"),
    ("PATCH", "/categories/3", "change_category"),
    ("DELETE", "/categories/3", "delete_category"),
]
all_endpoints = pytest.mark.parametrize(
    ("method", "path", "service"),
    ALL_ENDPOINTS,
    ids=["list", "create", "change", "delete"],
)
both_inputs = pytest.mark.parametrize(
    ("method", "path", "service"), ALL_ENDPOINTS[1:3], ids=["create", "change"]
)


@pytest.fixture
def services(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Log in a user and replace the services. Everything succeeds by default."""
    account = Account(USER_ID, "ana@example.com")
    monkeypatch.setattr(dependencies, "find_account", MagicMock(return_value=account))
    services = SimpleNamespace(
        list_categories=MagicMock(return_value=[MUSIC]),
        create_category=MagicMock(return_value=MUSIC),
        change_category=MagicMock(return_value=MUSIC),
        delete_category=MagicMock(return_value=None),
    )
    for name, service in vars(services).items():
        monkeypatch.setattr(categories, name, service)
    return services


def send(
    client: TestClient, method: str, path: str, body: Any = None, **headers: str
) -> Any:
    """Send a request as the logged-in user."""
    content = None if body is None else json.dumps(body)
    return client.request(
        method,
        path,
        content=content,
        headers=COOKIE | {"Content-Type": "application/json"} | headers,
    )


# ---------- Successful requests ----------


@pytest.mark.parametrize(
    ("method", "path", "body", "service", "arguments", "status", "answer"),
    [
        ("GET", "/categories", None, "list_categories", (), 200, [vars(MUSIC)]),
        (
            "POST",
            "/categories",
            {"name": "Music"},
            "create_category",
            ("Music",),
            201,
            vars(MUSIC),
        ),
        (
            "PATCH",
            "/categories/3",
            {"name": "Music"},
            "change_category",
            (3, {"name": "Music"}),
            200,
            vars(MUSIC),
        ),
        ("PATCH", "/categories/3", {}, "change_category", (3, {}), 200, vars(MUSIC)),
        ("DELETE", "/categories/3", None, "delete_category", (3,), 204, None),
    ],
    ids=["list", "create", "change", "change-nothing", "delete"],
)
def test_successful_request(
    method: str,
    path: str,
    body: Any,
    service: str,
    arguments: tuple[Any, ...],
    status: int,
    answer: Any,
    client: TestClient,
    services: SimpleNamespace,
) -> None:
    response = send(client, method, path, body)

    assert response.status_code == status
    assert (response.json() if response.content else None) == answer
    assert response.headers["cache-control"] == "no-store"
    # The user always comes from the session.
    assert getattr(services, service).call_args.args[1:] == (USER_ID, *arguments)


# ---------- Input ----------


@pytest.mark.parametrize(
    ("name", "saved"),
    [
        ("x", "x"),
        ("x" * 50, "x" * 50),
        ("  " + "x" * 50 + "\u3000", "x" * 50),
        ("Čaj & 音楽 👨‍👩‍👧", "Čaj & 音楽 👨‍👩‍👧"),
    ],
    ids=["1", "50", "spaces-at-both-ends", "unicode"],
)
@both_inputs
def test_valid_name(
    method: str,
    path: str,
    service: str,
    name: str,
    saved: str,
    client: TestClient,
    services: SimpleNamespace,
) -> None:
    assert send(client, method, path, {"name": name}).is_success

    passed_on = getattr(services, service).call_args.args[-1]
    assert passed_on in (saved, {"name": saved})


@pytest.mark.parametrize(
    "body",
    [
        {"name": ""},
        {"name": " \t\u00a0\u3000"},
        {"name": "x" * 51},
        {"name": None},
        {"name": 5},
        {"name": "two\nlines"},
        {"name": "two\u2028lines"},
        {"name": "zero\x00"},
        {"name": "incomplete \ud800"},
        {"name": "Music", "user_id": 8},
        {"name": "Music", "id": 8},
        ["Music"],
    ],
    ids=[
        "empty",
        "only-spaces",
        "51",
        "null",
        "number",
        "line-break",
        "line-separator",
        "zero-character",
        "incomplete-character",
        "user-id",
        "id",
        "list",
    ],
)
@both_inputs
def test_invalid_input_is_refused(
    method: str,
    path: str,
    service: str,
    body: Any,
    client: TestClient,
    services: SimpleNamespace,
) -> None:
    response = send(client, method, path, body)

    assert response.status_code == 422
    getattr(services, service).assert_not_called()


def test_name_is_required_when_creating(
    client: TestClient, services: SimpleNamespace
) -> None:
    assert send(client, "POST", "/categories", {}).status_code == 422
    services.create_category.assert_not_called()


@pytest.mark.parametrize("method", ["PATCH", "DELETE"])
def test_id_in_the_address(
    method: str, client: TestClient, services: SimpleNamespace
) -> None:
    for invalid in ("0", "-1", "abc", "1.5", str(MAX_ID + 1)):
        assert send(client, method, f"/categories/{invalid}", {}).status_code == 422
    services.change_category.assert_not_called()
    services.delete_category.assert_not_called()

    assert send(client, method, f"/categories/{MAX_ID}", {}).is_success


# ---------- Refused requests ----------


@pytest.mark.parametrize(
    ("method", "path", "service", "error", "status", "message"),
    [
        (*endpoint, error, status, message)
        for error, status, message, endpoints in [
            (
                CategoryNotFoundError,
                404,
                "This category does not exist.",
                ALL_ENDPOINTS[2:],
            ),
            (
                CategoryNameExistsError,
                409,
                "You already have a category with this name.",
                ALL_ENDPOINTS[1:3],
            ),
        ]
        for endpoint in endpoints
    ],
)
def test_errors_of_the_service(
    method: str,
    path: str,
    service: str,
    error: type[Exception],
    status: int,
    message: str,
    client: TestClient,
    services: SimpleNamespace,
) -> None:
    getattr(services, service).side_effect = error

    response = send(client, method, path, {"name": "Music"})

    assert response.status_code == status
    assert response.json() == {"detail": message}


@all_endpoints
def test_login_is_required(
    method: str, path: str, service: str, client: TestClient, services: SimpleNamespace
) -> None:
    dependencies.find_account.return_value = None

    response = send(client, method, path, {"name": "Music"})

    assert response.status_code == 401
    assert response.json() == {"detail": "You are not logged in."}
    getattr(services, service).assert_not_called()


@pytest.mark.parametrize(
    ("method", "path", "service"), ALL_ENDPOINTS[1:], ids=["create", "change", "delete"]
)
def test_other_origin_is_refused(
    method: str, path: str, service: str, client: TestClient, services: SimpleNamespace
) -> None:
    body = {"name": "Music"}

    response = send(client, method, path, body, Origin="http://example.com")

    assert response.status_code == 403
    getattr(services, service).assert_not_called()


@all_endpoints
def test_unavailable_database_reveals_nothing(
    method: str,
    path: str,
    service: str,
    client: TestClient,
    engine: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The real service runs here. Only its connection fails.
    account = Account(USER_ID, "ana@example.com")
    monkeypatch.setattr(dependencies, "find_account", lambda engine, token: account)
    engine.connect.side_effect = OperationalError("", {}, Exception("private-details"))

    response = send(client, method, path, {"name": "Music"})

    assert response.status_code == 503
    assert response.json() == {"detail": "The database is unavailable."}
