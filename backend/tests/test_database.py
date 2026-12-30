"""Tests for time limits on real connections to a fake PostgreSQL server."""

import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, event, text
from sqlalchemy.exc import IntegrityError, OperationalError

from app import database
from app.database import database_session, time_limit
from app.main import create_app
from app.services import auth
from app.services.health import is_database_available
from tests.fake_postgres import FakePostgres

# R19: /health must answer within this time.
LIMIT_SECONDS = 5
# SQLAlchemy allows 5 pooled connections and 10 additional ones.
MAX_CONNECTIONS = 15


@pytest.fixture
def server() -> Iterator[FakePostgres]:
    server = FakePostgres()
    yield server
    server.stop()


@pytest.fixture
def app(server: FakePostgres, monkeypatch: pytest.MonkeyPatch) -> Iterator[FastAPI]:
    """Create the real application, connected to the fake server."""
    monkeypatch.setenv("POSTGRES_PORT", str(server.port))
    app = create_app()
    yield app
    app.state.engine.dispose()


@pytest.fixture
def engine(app: FastAPI) -> Engine:
    """Replace the mocked engine from conftest.py with the real one."""
    return app.state.engine


def timed_health(app: FastAPI) -> tuple[int, float]:
    """Return the status of /health and how long the answer took."""
    start = time.monotonic()
    response = TestClient(app).get("/health")
    return response.status_code, time.monotonic() - start


def health_at_once(app: FastAPI, count: int) -> tuple[set[int], float]:
    """Send several requests at once. Return their statuses and the longest time."""
    with ThreadPoolExecutor(count) as executor:
        results = list(executor.map(timed_health, [app] * count))
    return {status for status, _ in results}, max(seconds for _, seconds in results)


def test_health_answers_in_time_and_recovers_when_connection_freezes(
    app: FastAPI, engine: Engine, server: FakePostgres
) -> None:
    assert timed_health(app)[0] == 200
    assert engine.pool.checkedin() == 1

    server.pause()
    # The first check finds the frozen connection. The second needs a new one.
    for _ in range(2):
        status, seconds = timed_health(app)
        assert status == 503
        assert seconds < LIMIT_SECONDS
        assert engine.pool.checkedout() == 0

    server.resume()
    assert timed_health(app)[0] == 200
    assert engine.pool.checkedout() == 0


def test_simultaneous_requests_stay_limited_while_database_is_frozen(
    app: FastAPI, engine: Engine, server: FakePostgres
) -> None:
    health_at_once(app, MAX_CONNECTIONS)
    server.pause()

    # More requests than connections, so some must wait for the pool.
    most_checked_out = 0
    with ThreadPoolExecutor(1) as executor:
        requests = executor.submit(health_at_once, app, MAX_CONNECTIONS + 5)
        while not requests.done():
            most_checked_out = max(most_checked_out, engine.pool.checkedout())
            time.sleep(0.01)
    statuses, seconds = requests.result()

    assert statuses == {503}
    assert seconds < LIMIT_SECONDS
    assert 0 < most_checked_out <= MAX_CONNECTIONS
    assert engine.pool.checkedout() == 0

    server.resume()
    assert timed_health(app)[0] == 200
    assert engine.pool.checkedout() == 0


def test_health_answers_in_time_when_all_connections_are_in_use(
    app: FastAPI, engine: Engine
) -> None:
    connections = [engine.connect() for _ in range(MAX_CONNECTIONS)]

    status, seconds = timed_health(app)

    assert status == 503
    assert seconds < LIMIT_SECONDS

    for connection in connections:
        connection.close()
    assert timed_health(app)[0] == 200
    assert engine.pool.checkedout() == 0


def test_no_connection_is_opened_when_too_little_time_is_left(
    engine: Engine, server: FakePostgres
) -> None:
    with pytest.raises(OperationalError), time_limit(1):
        engine.connect()

    assert server.connection_count == 0
    assert engine.pool.checkedout() == 0


def test_health_answers_in_time_when_database_is_slow_at_first_start(
    app: FastAPI, engine: Engine, server: FakePostgres
) -> None:
    # Each answer is fast enough alone, but the first connection needs several.
    server.delay = 0.8

    statuses, seconds = health_at_once(app, 5)

    assert statuses == {503}
    assert seconds < LIMIT_SECONDS
    assert engine.pool.checkedout() == 0

    server.delay = 0
    assert timed_health(app)[0] == 200


def test_health_accepts_slow_answers_within_the_limit(
    app: FastAPI, server: FakePostgres
) -> None:
    assert timed_health(app)[0] == 200
    server.delay = 0.3

    status, seconds = timed_health(app)

    assert status == 200
    assert seconds > server.delay


def test_frozen_connection_is_closed_and_not_used_again(
    engine: Engine, server: FakePostgres
) -> None:
    invalidated = []
    event.listen(engine, "invalidate", lambda raw, *_: invalidated.append(raw))

    with pytest.raises(OperationalError) as error:
        with time_limit(4), engine.connect() as connection:
            frozen = connection.connection.driver_connection
            server.pause()
            connection.execute(text("SELECT 1"))

    assert error.value.connection_invalidated
    assert invalidated == [frozen]
    assert frozen.closed
    assert engine.pool.checkedout() == 0

    server.resume()
    with engine.connect() as connection:
        assert connection.connection.driver_connection is not frozen
    assert server.connection_count == 2


@pytest.mark.parametrize("frozen", [False, True])
def test_time_limit_ends_with_the_health_check(
    frozen: bool, engine: Engine, server: FakePostgres, monkeypatch: pytest.MonkeyPatch
) -> None:
    if frozen:
        server.pause()
    assert is_database_available(engine) is not frozen
    assert database._deadline.get() is None
    server.resume()

    # A later query in the same thread may take longer than a health check allows.
    monkeypatch.setattr(database, "RESPONSE_TIMEOUT_SECONDS", 0.1)
    with engine.connect() as connection:
        server.delay = 0.3
        assert connection.scalar(text("SELECT 1")) == "1"


def test_time_limits_of_simultaneous_requests_are_separate() -> None:
    with time_limit(4), ThreadPoolExecutor(1) as executor:
        assert database._deadline.get() is not None
        assert executor.submit(database._deadline.get).result() is None


# ---------- database_session ----------


def transaction_commands(server: FakePostgres) -> list[str]:
    commands = ("BEGIN", "COMMIT", "ROLLBACK")
    return [query for query, _ in server.commands if query.startswith(commands)]


def test_database_session_saves_and_has_a_time_limit(
    engine: Engine, server: FakePostgres
) -> None:
    engine.connect().close()  # SQLAlchemy's first connection sends its own commands.
    server.commands.clear()

    with database_session(engine) as session:
        remaining = database._deadline.get() - time.monotonic()
        session.execute(text("SELECT 1"))

    assert 3 < remaining <= 4
    assert transaction_commands(server) == ["BEGIN", "COMMIT"]
    assert database._deadline.get() is None
    assert engine.pool.checkedout() == 0


def test_database_session_undoes_everything_after_an_error(
    engine: Engine, server: FakePostgres
) -> None:
    engine.connect().close()
    server.commands.clear()
    error = RuntimeError("Raised on purpose")

    with pytest.raises(RuntimeError) as raised:
        with database_session(engine) as session:
            session.execute(text("SELECT 1"))
            raise error

    assert raised.value is error
    assert transaction_commands(server) == ["BEGIN", "ROLLBACK"]
    assert database._deadline.get() is None
    assert engine.pool.checkedout() == 0


def test_failed_query_returns_the_connection_and_hides_its_values(
    engine: Engine, server: FakePostgres
) -> None:
    with pytest.raises(OperationalError) as raised:
        with database_session(engine) as session:
            session.execute(text("SELECT 1"))
            server.pause()
            session.execute(text("SELECT :value"), {"value": "private-value"})

    assert "SELECT" in str(raised.value)
    assert "private-value" not in str(raised.value)
    assert engine.pool.checkedout() == 0


def test_integrity_error_without_details_is_passed_on(
    engine: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Unlike the errors of Psycopg, this original error has no attribute "diag".
    error = IntegrityError("INSERT", {}, Exception("No details"))

    @contextmanager
    def failing_session(engine: Engine) -> Iterator[None]:
        raise error
        yield

    monkeypatch.setattr(auth, "database_session", failing_session)

    with pytest.raises(IntegrityError) as raised:
        auth.register(engine, "ana@example.com", "a long test phrase", None)

    assert raised.value is error
