"""Tests the login endpoints together with subtrack_test (V5 and V6).

Each TestClient has its own cookies and therefore stands for one browser. The fixture
committing_engine checks every connection and deletes all rows afterwards. "app" uses
it and must come before "connection" in each test, so that "connection" is closed
before the rows are deleted.
"""

import logging
from datetime import timedelta
from hashlib import sha256
from http.cookies import SimpleCookie
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Connection, Engine, text

from app import main
from tests.database.helpers import PAST, Row, insert_row, read_all_rows

ANA = "ana@example.com"
BEN = "ben@example.com"
PASSWORD = "a long test phrase"
COOKIE = "subtrack_session"
SEVEN_DAYS = timedelta(days=7)


@pytest.fixture
def app(committing_engine: Engine, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    """Create the real application with the checked engine for subtrack_test."""
    monkeypatch.setattr(
        main, "create_database_engine", lambda settings: committing_engine
    )
    return main.create_app()


def register(browser: TestClient, email: str = ANA) -> dict[str, Any]:
    response = browser.post(
        "/auth/register", json={"email": email, "password": PASSWORD}
    )
    assert response.status_code == 201
    return response.json()


def read_table(connection: Connection, table: str) -> list[Row]:
    return list(read_all_rows(connection, [table]).values())


# ---------- Complete process ----------


def test_register_read_account_and_log_out(
    app: FastAPI, connection: Connection
) -> None:
    browser = TestClient(app)

    account = register(browser)
    token = browser.cookies[COOKIE]
    me = browser.get("/auth/me")

    [user] = read_table(connection, "users")
    assert account == {"id": user["id"], "email": ANA}
    assert (me.status_code, me.json()) == (200, account)

    assert browser.post("/auth/logout").status_code == 204

    assert COOKIE not in browser.cookies
    assert browser.get("/auth/me").status_code == 401
    # The old token no longer works, even if someone kept a copy.
    copied = {"Cookie": f"{COOKIE}={token}"}
    assert TestClient(app).get("/auth/me", headers=copied).status_code == 401
    assert read_table(connection, "sessions") == []


def test_login_in_another_browser(app: FastAPI) -> None:
    first, second = TestClient(app), TestClient(app)
    account = register(first)
    register(TestClient(app), BEN)

    login = second.post(
        "/auth/login", json={"email": " ANA@example.com ", "password": PASSWORD}
    )

    assert (login.status_code, login.json()) == (200, account)
    assert second.get("/auth/me").json() == account
    # The first browser stays logged in, also after the second one logs out.
    assert second.post("/auth/logout").status_code == 204
    assert first.get("/auth/me").json() == account


@pytest.mark.parametrize("path", ["/auth/register", "/auth/login"])
def test_cookie_belongs_to_the_saved_session(
    app: FastAPI, connection: Connection, path: str
) -> None:
    browser = TestClient(app)
    if path == "/auth/login":
        register(browser)
        assert browser.post("/auth/logout").status_code == 204

    response = browser.post(path, json={"email": ANA, "password": PASSWORD})

    cookie = SimpleCookie(response.headers["set-cookie"])[COOKIE]
    assert cookie["httponly"] is True
    assert cookie["samesite"] == "lax"
    [session] = read_table(connection, "sessions")
    assert session["token_hash"] == sha256(cookie.value.encode()).hexdigest()
    # The cookie and the session end after the same time.
    assert session["expires_at"] - session["created_at"] == SEVEN_DAYS
    assert cookie["max-age"] == str(int(SEVEN_DAYS.total_seconds()))

    deleted = browser.post("/auth/logout").headers["set-cookie"]
    assert SimpleCookie(deleted)[COOKIE]["max-age"] == "0"


# ---------- Refused attempts ----------


@pytest.mark.parametrize("email", [ANA, "Ana@Example.COM"], ids=["same", "capitals"])
def test_duplicate_email_is_refused(
    app: FastAPI, connection: Connection, email: str
) -> None:
    browser = TestClient(app)
    account = register(browser)
    before = read_all_rows(connection)

    response = browser.post(
        "/auth/register", json={"email": email, "password": "another long phrase"}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "This email is already registered."}
    assert read_all_rows(connection) == before
    # The browser is still logged in with its old cookie.
    assert browser.get("/auth/me").json() == account


def test_all_kinds_of_wrong_login_data_get_the_same_answer(
    app: FastAPI, connection: Connection
) -> None:
    browser = TestClient(app)
    account = register(browser)
    sample_user = {
        "email": "sample@example.com",
        "password_hash": "!seed-user-cannot-log-in",
    }
    insert_row(connection, "users", sample_user)
    connection.commit()
    before = read_all_rows(connection)

    unknown_email, wrong_password, invalid_hash = (
        browser.post("/auth/login", json={"email": email, "password": password})
        for email, password in (
            ("unknown@example.com", PASSWORD),
            (ANA, "another long phrase"),
            ("sample@example.com", PASSWORD),
        )
    )

    assert unknown_email.status_code == 401
    assert unknown_email.json() == {"detail": "The email or password is wrong."}
    for other in (wrong_password, invalid_hash):
        assert other.status_code == unknown_email.status_code
        assert other.content == unknown_email.content
        assert other.headers == unknown_email.headers
    assert read_all_rows(connection) == before
    assert browser.get("/auth/me").json() == account


def test_spaces_belong_to_the_password(app: FastAPI) -> None:
    browser = TestClient(app)
    data = {"email": ANA, "password": f"  {PASSWORD}  "}
    assert browser.post("/auth/register", json=data).status_code == 201

    without_spaces = data | {"password": PASSWORD}
    assert browser.post("/auth/login", json=without_spaces).status_code == 401
    assert browser.post("/auth/login", json=data).status_code == 200


def test_request_from_another_website_changes_nothing(
    app: FastAPI, connection: Connection
) -> None:
    browser = TestClient(app)
    account = register(browser)
    before = read_all_rows(connection)

    for path, email in (
        ("/auth/register", BEN),
        ("/auth/login", ANA),
        ("/auth/logout", ANA),
    ):
        response = browser.post(
            path,
            json={"email": email, "password": PASSWORD},
            headers={"Origin": "http://example.com"},
        )
        assert response.status_code == 403

    assert read_all_rows(connection) == before
    assert browser.get("/auth/me").json() == account


# ---------- Expiry ----------


def test_expired_session_is_refused_and_deleted_at_the_next_login(
    app: FastAPI, connection: Connection
) -> None:
    browser = TestClient(app)
    account = register(browser)
    connection.execute(
        text("UPDATE sessions SET created_at = :start, expires_at = :end"),
        {"start": PAST, "end": PAST + SEVEN_DAYS},
    )
    connection.commit()

    assert browser.get("/auth/me").status_code == 401

    # Another browser logs in, so the expired session is not the one of its cookie.
    other_browser = TestClient(app)
    login = other_browser.post(
        "/auth/login", json={"email": ANA, "password": PASSWORD}
    )

    assert (login.status_code, login.json()) == (200, account)
    [session] = read_table(connection, "sessions")
    token = other_browser.cookies[COOKIE]
    assert session["token_hash"] == sha256(token.encode()).hexdigest()


# ---------- Two users ----------


def test_supplied_id_never_changes_the_account(app: FastAPI) -> None:
    ana_browser, ben_browser = TestClient(app), TestClient(app)
    ana, ben = register(ana_browser), register(ben_browser, BEN)
    assert ana["id"] != ben["id"]

    for browser, own, other in ((ana_browser, ana, ben), (ben_browser, ben, ana)):
        ids = {"id": other["id"], "user_id": other["id"]}
        for additions in (
            {"params": ids},
            {"json": ids | {"email": other["email"]}},
            {"headers": {"X-User-ID": str(other["id"])}},
        ):
            response = browser.request("GET", "/auth/me", **additions)
            assert (response.status_code, response.json()) == (200, own)

    # Without a session, an ID is not enough.
    response = TestClient(app).get("/auth/me", params={"user_id": ana["id"]})
    assert response.status_code == 401


def test_supplied_id_is_ignored_during_registration(app: FastAPI) -> None:
    ana_browser, ben_browser = TestClient(app), TestClient(app)
    ana = register(ana_browser)
    ids = {"id": ana["id"], "user_id": ana["id"]}

    response = ben_browser.post(
        "/auth/register", json=ids | {"email": BEN, "password": PASSWORD}
    )

    assert response.status_code == 201
    assert response.json()["id"] != ana["id"]
    assert ben_browser.get("/auth/me").json() == response.json()
    assert ana_browser.get("/auth/me").json() == ana


# ---------- Private values ----------


def test_password_and_tokens_stay_out_of_the_log(
    app: FastAPI, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    browser = TestClient(app)

    register(browser)
    tokens = [browser.cookies[COOKIE]]
    data = {"email": ANA, "password": PASSWORD}
    assert browser.post("/auth/login", json=data).status_code == 200
    tokens.append(browser.cookies[COOKIE])
    assert browser.post("/auth/register", json=data).status_code == 409
    assert browser.post("/auth/logout").status_code == 204

    assert tokens[0] != tokens[1]
    for private in (PASSWORD, *tokens):
        assert private not in caplog.text
