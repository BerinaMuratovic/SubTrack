"""Tests registration, login and sessions in subtrack_test (V5 and V7).

The tested code saves its own changes. The fixture committing_engine checks every
connection and deletes all rows afterwards. It must come before "connection" in each
test, so that "connection" is closed before the rows are deleted.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from hashlib import sha256
from threading import Barrier
from typing import Any

import pytest
from sqlalchemy import Connection, Engine, event
from sqlalchemy.exc import IntegrityError

from app.services import auth
from app.services.auth import (
    Account,
    EmailAlreadyRegisteredError,
    NewLogin,
    WrongLoginDataError,
    find_account,
    log_in,
    log_out,
    register,
)
from tests.database.helpers import PAST, Row, insert_row, read_all_rows

ANA = "ana@example.com"
BEN = "ben@example.com"
NEW = "new@example.com"
PASSWORD = "a long test phrase"
SEVEN_DAYS = timedelta(days=7)


# ---------- Tools ----------


def hash_of(token: str) -> str:
    """Calculate the expected hash without the tested code."""
    return sha256(token.encode()).hexdigest()


def read_table(connection: Connection, table: str) -> list[Row]:
    return list(read_all_rows(connection, [table]).values())


def stored_hashes(connection: Connection) -> set[str]:
    return {row["token_hash"] for row in read_table(connection, "sessions")}


def save_expired_session(connection: Connection, user_id: int, token: str) -> None:
    values = {
        "user_id": user_id,
        "token_hash": hash_of(token),
        "created_at": PAST,
        "expires_at": PAST + SEVEN_DAYS,
    }
    insert_row(connection, "sessions", values)
    connection.commit()


def start_session(engine: Engine, method: str, old_token: str | None) -> NewLogin:
    """Register a new user or log Ana in."""
    if method == "register":
        return register(engine, NEW, PASSWORD, old_token)
    return log_in(engine, ANA, PASSWORD, old_token)


both_methods = pytest.mark.parametrize("method", ["register", "log_in"])


# ---------- Registration ----------


def test_registration_saves_user_and_session(
    committing_engine: Engine, connection: Connection
) -> None:
    new = register(committing_engine, ANA, PASSWORD, None)

    [user] = read_table(connection, "users")
    [session] = read_table(connection, "sessions")
    assert user["email"] == ANA
    assert user["password_hash"].startswith("$argon2id$")
    assert session["user_id"] == user["id"]
    # Only the hash of the token is stored.
    assert session["token_hash"] == hash_of(new.token)
    assert session["expires_at"] - session["created_at"] == SEVEN_DAYS
    assert new.account == Account(user["id"], ANA)
    assert new.token not in repr(new)


def test_duplicate_email_changes_nothing(
    committing_engine: Engine, connection: Connection
) -> None:
    ana = register(committing_engine, ANA, PASSWORD, None)
    before = read_all_rows(connection)

    with pytest.raises(EmailAlreadyRegisteredError) as raised:
        register(committing_engine, ANA, "another long phrase", ana.token)

    # The original error contains the email and must not stay attached.
    assert raised.value.__context__ is None
    assert read_all_rows(connection) == before
    assert find_account(committing_engine, ana.token) == ana.account


def test_simultaneous_registrations_create_one_user(
    committing_engine: Engine, connection: Connection
) -> None:
    both_connected = Barrier(2)
    server_processes = set()

    def wait_for_the_other(opened: Connection) -> None:
        server_processes.add(opened.connection.driver_connection.info.backend_pid)
        both_connected.wait(timeout=3)

    def try_to_register(_: int) -> str:
        try:
            register(committing_engine, ANA, PASSWORD, None)
        except EmailAlreadyRegisteredError:
            return "refused"
        return "created"

    # Called after the safety checks, because it is added later.
    event.listen(committing_engine, "engine_connect", wait_for_the_other)
    with ThreadPoolExecutor(2) as executor:
        results = sorted(executor.map(try_to_register, range(2)))

    assert results == ["created", "refused"]
    assert len(server_processes) == 2
    assert len(read_table(connection, "users")) == 1
    assert len(read_table(connection, "sessions")) == 1


# ---------- Login ----------


def test_login_starts_another_session(
    committing_engine: Engine, connection: Connection
) -> None:
    first = register(committing_engine, ANA, PASSWORD, None)

    second = log_in(committing_engine, ANA, PASSWORD, None)

    assert second.account == first.account
    assert second.token != first.token
    sessions = read_table(connection, "sessions")
    assert {row["token_hash"] for row in sessions} == {
        hash_of(first.token),
        hash_of(second.token),
    }
    for row in sessions:
        assert row["expires_at"] - row["created_at"] == SEVEN_DAYS


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("unknown@example.com", PASSWORD),
        (ANA, "another long phrase"),
        ("sample@example.com", PASSWORD),
    ],
    ids=["unknown-email", "wrong-password", "invalid-hash"],
)
def test_failed_login_changes_nothing(
    committing_engine: Engine, connection: Connection, email: str, password: str
) -> None:
    ana = register(committing_engine, ANA, PASSWORD, None)
    sample_user = {
        "email": "sample@example.com",
        "password_hash": "!seed-user-cannot-log-in",
    }
    insert_row(connection, "users", sample_user)
    connection.commit()
    before = read_all_rows(connection)

    with pytest.raises(WrongLoginDataError) as raised:
        log_in(committing_engine, email, password, ana.token)

    # The error never says what was wrong.
    assert raised.value.args == ()
    assert read_all_rows(connection) == before
    assert find_account(committing_engine, ana.token) == ana.account


# ---------- Replacing a session ----------


@both_methods
@pytest.mark.parametrize("cookie", ["own", "none", "unknown"])
def test_only_the_session_of_the_cookie_is_replaced(
    committing_engine: Engine, connection: Connection, method: str, cookie: str
) -> None:
    ana = register(committing_engine, ANA, PASSWORD, None)
    other_device = log_in(committing_engine, ANA, PASSWORD, None)
    ben = register(committing_engine, BEN, PASSWORD, None)
    old_token = {"own": ana.token, "none": None, "unknown": "unknown-token"}[cookie]

    new = start_session(committing_engine, method, old_token)

    remaining = {ana.token, other_device.token, ben.token, new.token} - {old_token}
    assert stored_hashes(connection) == {hash_of(token) for token in remaining}


@both_methods
def test_error_after_deleting_the_old_session_undoes_everything(
    committing_engine: Engine,
    connection: Connection,
    method: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ana = register(committing_engine, ANA, PASSWORD, None)
    other_device = log_in(committing_engine, ANA, PASSWORD, None)
    before = read_all_rows(connection)
    # A token that is already in use violates a different unique rule.
    monkeypatch.setattr(auth, "create_token", lambda: other_device.token)
    deleted_rows = []

    def record(conn: Any, cursor: Any, statement: str, *args: Any) -> None:
        if statement.startswith("DELETE"):
            deleted_rows.append(cursor.rowcount)

    event.listen(committing_engine, "after_cursor_execute", record)
    with pytest.raises(IntegrityError) as raised:
        start_session(committing_engine, method, ana.token)

    assert raised.value.orig.diag.constraint_name == "uq_sessions_token_hash"
    # The old session had really been deleted, so there was something to undo.
    assert sum(deleted_rows) == 1
    assert read_all_rows(connection) == before
    assert find_account(committing_engine, ana.token) == ana.account


# ---------- Expiry ----------


def test_expired_session_is_refused(
    committing_engine: Engine, connection: Connection
) -> None:
    ana = register(committing_engine, ANA, PASSWORD, None)
    save_expired_session(connection, ana.account.id, "expired-token")

    assert find_account(committing_engine, "expired-token") is None
    assert find_account(committing_engine, ana.token) == ana.account


def test_login_deletes_only_the_expired_sessions_of_this_user(
    committing_engine: Engine, connection: Connection
) -> None:
    ana = register(committing_engine, ANA, PASSWORD, None)
    ben = register(committing_engine, BEN, PASSWORD, None)
    save_expired_session(connection, ana.account.id, "expired-ana")
    save_expired_session(connection, ben.account.id, "expired-ben")

    new = log_in(committing_engine, ANA, PASSWORD, None)

    remaining = {ana.token, ben.token, new.token, "expired-ben"}
    assert stored_hashes(connection) == {hash_of(token) for token in remaining}


# ---------- Logout and current user ----------


def test_logout_ends_only_this_session(committing_engine: Engine) -> None:
    ana = register(committing_engine, ANA, PASSWORD, None)
    other_device = log_in(committing_engine, ANA, PASSWORD, None)

    log_out(committing_engine, ana.token)

    assert find_account(committing_engine, ana.token) is None
    assert find_account(committing_engine, other_device.token) == ana.account


def test_logout_with_an_unknown_token_changes_nothing(
    committing_engine: Engine, connection: Connection
) -> None:
    register(committing_engine, ANA, PASSWORD, None)
    before = read_all_rows(connection)

    log_out(committing_engine, "unknown-token")

    assert read_all_rows(connection) == before


def test_unknown_token_has_no_account(committing_engine: Engine) -> None:
    register(committing_engine, ANA, PASSWORD, None)

    assert find_account(committing_engine, "unknown-token") is None


def test_each_session_belongs_to_its_own_user(committing_engine: Engine) -> None:
    ana = register(committing_engine, ANA, PASSWORD, None)
    ben = register(committing_engine, BEN, PASSWORD, None)

    assert ana.account.id != ben.account.id
    assert find_account(committing_engine, ana.token) == Account(ana.account.id, ANA)
    assert find_account(committing_engine, ben.token) == Account(ben.account.id, BEN)


# ---------- Connections ----------


@pytest.mark.parametrize(
    ("method", "slow_step"),
    [("register", "hash_password"), ("log_in", "is_password_correct")],
    ids=["register", "log_in"],
)
def test_no_connection_is_in_use_during_the_slow_step(
    committing_engine: Engine,
    method: str,
    slow_step: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    register(committing_engine, ANA, PASSWORD, None)
    original = getattr(auth, slow_step)
    connections_in_use = []

    def record(*args: Any) -> Any:
        connections_in_use.append(committing_engine.pool.checkedout())
        return original(*args)

    monkeypatch.setattr(auth, slow_step, record)

    start_session(committing_engine, method, None)

    assert connections_in_use == [0]
