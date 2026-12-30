"""Tests the four login endpoints without PostgreSQL (V4 to V7).

Most tests replace the services with stand-ins, so that only the work of the endpoints
is tested. tests/database/test_auth_requests.py tests everything together.
"""

import json
import logging
import traceback
from http.cookies import Morsel, SimpleCookie
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from app import dependencies
from app.main import create_app
from app.services import auth
from app.services.auth import (
    Account,
    EmailAlreadyRegisteredError,
    NewLogin,
    WrongLoginDataError,
)

EMAIL = "ana@example.com"
PASSWORD = "a long test phrase"
LOGIN_DATA = {"email": EMAIL, "password": PASSWORD}
ACCOUNT = Account(7, EMAIL)
TOKEN = "new-test-token"
OLD_COOKIE = {"Cookie": "subtrack_session=old-test-token"}

REGISTER = "/auth/register"
LOGIN = "/auth/login"
LOGOUT = "/auth/logout"
ME = "/auth/me"

# Database errors whose messages contain details that must stay private.
PRIVATE_DETAILS = "postgresql://test-user:test-password@127.0.0.1:5432/test-db"
CONNECTION_ERROR = OperationalError("SELECT 1", {}, Exception(PRIVATE_DETAILS))
POOL_ERROR = PoolTimeoutError(PRIVATE_DETAILS)

both_inputs = pytest.mark.parametrize("path", [REGISTER, LOGIN])
both_cookie_settings = pytest.mark.parametrize(
    ("setting", "secure"), [("true", True), ("false", False)]
)


@pytest.fixture
def services(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Replace the services. Everything succeeds by default."""
    services = SimpleNamespace(
        register=MagicMock(return_value=NewLogin(ACCOUNT, TOKEN)),
        log_in=MagicMock(return_value=NewLogin(ACCOUNT, TOKEN)),
        log_out=MagicMock(return_value=None),
        find_account=MagicMock(return_value=ACCOUNT),
    )
    for name in ("register", "log_in", "log_out"):
        monkeypatch.setattr(auth, name, getattr(services, name))
    monkeypatch.setattr(dependencies, "find_account", services.find_account)
    return services


def service_for(services: SimpleNamespace, path: str) -> MagicMock:
    return {
        REGISTER: services.register,
        LOGIN: services.log_in,
        LOGOUT: services.log_out,
        ME: services.find_account,
    }[path]


def read_cookie(set_cookie: str) -> Morsel:
    return SimpleCookie(set_cookie)["subtrack_session"]


# ---------- Successful requests ----------


@pytest.mark.parametrize(("path", "status"), [(REGISTER, 201), (LOGIN, 200)])
def test_successful_login_returns_only_the_account(
    path: str, status: int, client: TestClient, services: SimpleNamespace
) -> None:
    response = client.post(path, json=LOGIN_DATA, headers=OLD_COOKIE)

    assert response.status_code == status
    assert response.json() == {"id": 7, "email": EMAIL}
    assert response.headers["cache-control"] == "no-store"
    # The token of the old cookie is passed on, so that its session can be replaced.
    arguments = service_for(services, path).call_args.args[1:]
    assert arguments == (EMAIL, PASSWORD, "old-test-token")


def test_own_account_is_returned(client: TestClient, services: SimpleNamespace) -> None:
    response = client.get(ME, headers=OLD_COOKIE)

    assert response.status_code == 200
    assert response.json() == {"id": 7, "email": EMAIL}
    assert response.headers["cache-control"] == "no-store"
    assert services.find_account.call_args.args[1:] == ("old-test-token",)


def test_logout_ends_the_session_of_the_cookie(
    client: TestClient, services: SimpleNamespace
) -> None:
    response = client.post(LOGOUT, headers=OLD_COOKIE)

    assert response.status_code == 204
    assert response.content == b""
    assert services.log_out.call_args.args[1:] == ("old-test-token",)


# ---------- Cookie ----------


@both_cookie_settings
@both_inputs
def test_cookie_has_the_required_properties(
    path: str,
    setting: str,
    secure: bool,
    services: SimpleNamespace,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SESSION_COOKIE_SECURE", setting)

    response = TestClient(create_app()).post(path, json=LOGIN_DATA)

    [header] = response.headers.get_list("set-cookie")
    cookie = read_cookie(header)
    assert cookie.value == TOKEN
    assert cookie["httponly"] is True
    assert cookie["samesite"] == "lax"
    assert cookie["path"] == "/"
    assert cookie["max-age"] == str(7 * 24 * 60 * 60)
    # Without a domain, the cookie is not sent to other subdomains.
    assert cookie["domain"] == ""
    assert bool(cookie["secure"]) is secure


@both_cookie_settings
def test_logout_deletes_the_cookie(
    setting: str,
    secure: bool,
    services: SimpleNamespace,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SESSION_COOKIE_SECURE", setting)

    response = TestClient(create_app()).post(LOGOUT, headers=OLD_COOKIE)

    [header] = response.headers.get_list("set-cookie")
    cookie = read_cookie(header)
    assert cookie.value == ""
    # The browser deletes the cookie at once. The path must be the same as before.
    assert cookie["max-age"] == "0"
    assert cookie["path"] == "/"
    assert bool(cookie["secure"]) is secure


# ---------- Input: email ----------


@pytest.mark.parametrize(
    ("entered", "prepared"),
    [
        ("  Ana@Example.COM \t", EMAIL),
        ("ana.b+test@mail.example.com", "ana.b+test@mail.example.com"),
        ("a" * 249 + "@b.co", "a" * 249 + "@b.co"),
    ],
    ids=["spaces-and-capitals", "special-characters", "254-characters"],
)
@both_inputs
def test_email_is_prepared(
    path: str,
    entered: str,
    prepared: str,
    client: TestClient,
    services: SimpleNamespace,
) -> None:
    response = client.post(path, json={"email": entered, "password": PASSWORD})

    assert response.is_success
    assert service_for(services, path).call_args.args[1] == prepared


@pytest.mark.parametrize(
    "email",
    [
        "",
        "ana.example.com",
        "@example.com",
        "ana@example",
        "ana@.com",
        "ana@example.",
        "ana@@example.com",
        "ana b@example.com",
        "ana\u0000@example.com",
        "änä@example.com",
        # The Kelvin sign would become a normal k in lowercase.
        "\u212a@example.com",
        "a" * 250 + "@b.co",
    ],
    ids=[
        "empty",
        "no-at-sign",
        "no-name",
        "no-dot",
        "nothing-before-dot",
        "nothing-after-dot",
        "two-at-signs",
        "space-inside",
        "null-character",
        "not-ascii",
        "kelvin-sign",
        "255-characters",
    ],
)
@both_inputs
def test_invalid_email_is_refused(
    path: str, email: str, client: TestClient, services: SimpleNamespace
) -> None:
    response = client.post(path, json={"email": email, "password": PASSWORD})

    assert response.status_code == 422
    [problem] = response.json()["detail"]
    assert problem["loc"] == ["body", "email"]
    assert PASSWORD not in response.text
    service_for(services, path).assert_not_called()


# ---------- Input: password ----------


@pytest.mark.parametrize(
    ("path", "password"),
    [
        (REGISTER, "x" * 15),
        (REGISTER, "x" * 128),
        (REGISTER, "  spaces at both ends  "),
        (LOGIN, "x"),
        (LOGIN, "x" * 128),
        (LOGIN, "  spaces at both ends  "),
    ],
    ids=[
        "register-15",
        "register-128",
        "register-spaces",
        "login-1",
        "login-128",
        "login-spaces",
    ],
)
def test_password_is_passed_on_unchanged(
    path: str, password: str, client: TestClient, services: SimpleNamespace
) -> None:
    response = client.post(path, json={"email": EMAIL, "password": password})

    assert response.is_success
    assert service_for(services, path).call_args.args[2] == password


@pytest.mark.parametrize(
    ("path", "password"),
    [
        (REGISTER, "private-value!"),
        (REGISTER, "private-value" + "x" * 116),
        (LOGIN, "private-value" + "x" * 116),
        (REGISTER, ["private-value"]),
        (LOGIN, ["private-value"]),
    ],
    ids=["register-14", "register-129", "login-129", "register-list", "login-list"],
)
def test_invalid_password_is_refused_and_not_repeated(
    path: str,
    password: str | list[str],
    client: TestClient,
    services: SimpleNamespace,
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)

    response = client.post(path, json={"email": EMAIL, "password": password})

    assert response.status_code == 422
    [problem] = response.json()["detail"]
    assert problem.keys() == {"loc", "msg"}
    assert problem["loc"] == ["body", "password"]
    for output in (response.text, caplog.text):
        assert "private-value" not in output
    service_for(services, path).assert_not_called()


@pytest.mark.parametrize(
    "body",
    [
        # An incomplete Unicode character cannot be hashed.
        json.dumps({"email": EMAIL, "password": "private-value-1234\ud800"}),
        '{"email": "ana@example.com", "password": "private-value-1234"',
        json.dumps(["private-value-1234"]),
    ],
    ids=["incomplete-character", "damaged-json", "list"],
)
@both_inputs
def test_invalid_body_is_refused_and_not_repeated(
    path: str, body: str, client: TestClient, services: SimpleNamespace
) -> None:
    headers = {"Content-Type": "application/json"}

    response = client.post(path, content=body, headers=headers)

    assert response.status_code == 422
    assert "private-value" not in response.text
    service_for(services, path).assert_not_called()


# ---------- Refused by the services ----------


@pytest.mark.parametrize(
    ("path", "error", "status", "message"),
    [
        (
            REGISTER,
            EmailAlreadyRegisteredError,
            409,
            "This email is already registered.",
        ),
        (LOGIN, WrongLoginDataError, 401, "The email or password is wrong."),
    ],
    ids=["register", "login"],
)
def test_refused_attempt_changes_no_cookie(
    path: str,
    error: type[Exception],
    status: int,
    message: str,
    client: TestClient,
    services: SimpleNamespace,
) -> None:
    service_for(services, path).side_effect = error

    response = client.post(path, json=LOGIN_DATA, headers=OLD_COOKIE)

    assert response.status_code == status
    assert response.json() == {"detail": message}
    assert "set-cookie" not in response.headers


def test_unknown_session_is_not_logged_in(
    client: TestClient, services: SimpleNamespace
) -> None:
    services.find_account.return_value = None

    response = client.get(ME, headers=OLD_COOKIE)

    assert response.status_code == 401
    assert response.json() == {"detail": "You are not logged in."}


# ---------- Origin ----------


@pytest.mark.parametrize(
    "headers", [{"Origin": "http://localhost:5173"}, {}], ids=["listed", "missing"]
)
@pytest.mark.parametrize("path", [REGISTER, LOGIN, LOGOUT])
def test_listed_or_missing_origin_is_accepted(
    path: str, headers: dict[str, str], client: TestClient, services: SimpleNamespace
) -> None:
    response = client.post(path, json=LOGIN_DATA, headers=headers | OLD_COOKIE)

    assert response.is_success
    service_for(services, path).assert_called_once()


@pytest.mark.parametrize(
    "origin",
    [
        "http://example.com",
        "null",
        "http://localhost:5173.example.com",
        "https://localhost:5173",
        "http://localhost:8000",
    ],
    ids=["other", "null", "similar", "other-protocol", "other-port"],
)
@pytest.mark.parametrize("path", [REGISTER, LOGIN, LOGOUT])
def test_other_origin_never_reaches_the_endpoint(
    path: str, origin: str, client: TestClient, services: SimpleNamespace
) -> None:
    response = client.post(
        path, json=LOGIN_DATA, headers={"Origin": origin} | OLD_COOKIE
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "This website may not send this request."}
    assert "set-cookie" not in response.headers
    service_for(services, path).assert_not_called()


def test_missing_origin_does_not_replace_the_login(
    client: TestClient, services: SimpleNamespace
) -> None:
    assert client.get(ME).status_code == 401


# ---------- Unavailable database ----------


@pytest.mark.parametrize("error", [CONNECTION_ERROR, POOL_ERROR], ids=["lost", "pool"])
@pytest.mark.parametrize(
    ("method", "path"),
    [("POST", REGISTER), ("POST", LOGIN), ("POST", LOGOUT), ("GET", ME)],
    ids=["register", "login", "logout", "me"],
)
def test_unavailable_database_reveals_nothing(
    method: str,
    path: str,
    error: Exception,
    client: TestClient,
    engine: MagicMock,
    caplog: pytest.LogCaptureFixture,
) -> None:
    # The real services run here. Only the connection fails.
    engine.connect.side_effect = error

    response = client.request(method, path, json=LOGIN_DATA, headers=OLD_COOKIE)

    assert response.status_code == 503
    assert response.json() == {"detail": "The database is unavailable."}
    # The browser keeps its cookie, so the session still works afterwards.
    assert "set-cookie" not in response.headers
    # The failure is logged, but only by its type.
    assert type(error).__name__ in caplog.text
    for output in (response.text, caplog.text):
        for private in ("postgresql://", "test-password", PASSWORD, "old-test-token"):
            assert private not in output


def test_requests_without_a_cookie_do_not_need_the_database(
    client: TestClient, engine: MagicMock
) -> None:
    engine.connect.side_effect = CONNECTION_ERROR

    assert client.get(ME).status_code == 401
    assert client.post(LOGOUT).status_code == 204
    engine.connect.assert_not_called()


# ---------- Private values ----------


@both_inputs
def test_password_and_token_stay_out_of_answers_and_logs(
    path: str,
    client: TestClient,
    services: SimpleNamespace,
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)

    response = client.post(path, json=LOGIN_DATA, headers=OLD_COOKIE)

    assert response.is_success
    for private in (PASSWORD, TOKEN, "old-test-token"):
        assert private not in response.text
        assert private not in caplog.text


@both_inputs
def test_unexpected_error_does_not_contain_private_values(
    path: str, client: TestClient, services: SimpleNamespace
) -> None:
    service_for(services, path).side_effect = RuntimeError("Raised on purpose")

    # The server writes this error, including its traceback, to its log.
    with pytest.raises(RuntimeError) as raised:
        client.post(path, json=LOGIN_DATA, headers=OLD_COOKIE)
    log_text = "".join(traceback.format_exception(raised.value))

    quiet_client = TestClient(client.app, raise_server_exceptions=False)
    response = quiet_client.post(path, json=LOGIN_DATA, headers=OLD_COOKIE)

    assert "Raised on purpose" in log_text
    assert response.status_code == 500
    assert response.text == "Internal Server Error"
    for private in (PASSWORD, "old-test-token"):
        assert private not in log_text
