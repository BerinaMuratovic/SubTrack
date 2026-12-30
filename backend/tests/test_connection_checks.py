"""Tests the protection of the database tests with fake servers, without PostgreSQL.

Every test uses the decorator hide_values, so that a failing test shows no
connection details.
"""

import asyncio
import functools
import io
import logging
import re
import socket
import time
import traceback
from collections.abc import Callable, Iterator
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import dataclass, field
from typing import Any

# All tested modules are loaded here, before a nested pytest session starts. This
# includes SQLAlchemy's module for Psycopg, although its name is not used below.
import psycopg
import pytest
import sqlalchemy.dialects.postgresql.psycopg  # noqa: F401
from alembic import command
from psycopg import generators, pq
from pydantic import ValidationError
from sqlalchemy import URL, create_engine, text

from app import config, connection_checks, database
from app.config import Settings
from app.connection_checks import ConnectionCheckError
from tests import safe_test_database
from tests.conftest import TEST_ENVIRONMENT
from tests.fake_postgres import (
    FakePostgres,
    PortNotAllowedError,
    PortProtection,
    allow_only_ports,
)
from tests.safe_test_database import (
    ADMINISTRATIVE_DATABASE,
    TEST_DATABASE,
    alembic_config,
    create_test_database,
    load_settings,
    open_connection,
    open_test_engine,
    rebuild,
    rebuild_test_database,
)

STANDARD_PORT = 5432
# Below the ports that Windows and Linux give to a fake server.
OTHER_PORT = 15432


# ---------- Output without connection details ----------


class ValueFoundError(AssertionError):
    """A value was found. The message contains only labels."""


def find_values(output: str, values: dict[str, str]) -> list[str]:
    """Return the labels of all values that occur as a complete name or number."""
    return [
        label
        for label, value in values.items()
        if re.search(rf"(?<!\w){re.escape(value)}(?!\w)", output)
    ]


def assert_no_values(output: str, values: dict[str, str], place: str) -> None:
    if labels := find_values(output, values):
        raise ValueFoundError(f"{', '.join(labels)} found in the {place}")


class OutputCollector(logging.Handler):
    """Keeps logs and printed output in memory."""

    def __init__(self) -> None:
        super().__init__()
        self.records: list[logging.LogRecord] = []
        self.stream = io.StringIO()

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)
        self.stream.write(self.format(record) + "\n")


@contextmanager
def collect_output() -> Iterator[OutputCollector]:
    """Collect all output, so that pytest cannot show it."""
    collector = OutputCollector()
    root = logging.getLogger()
    previous_handlers = root.handlers
    root.handlers = [collector]
    try:
        with redirect_stdout(collector.stream), redirect_stderr(collector.stream):
            yield collector
    finally:
        root.handlers = previous_handlers


def describe(error: BaseException) -> str:
    """Return the type of an error and its line in this file."""
    lines = [
        frame.lineno
        for frame in traceback.extract_tb(error.__traceback__)
        if frame.filename == __file__
    ]
    line = lines[-1] if lines else "unknown"
    return f"{type(error).__name__} in test_connection_checks.py, line {line}"


def hide_values(test: Callable[..., None]) -> Callable[..., None]:
    """Replace an unexpected error of a test with its type and line."""

    @functools.wraps(test)
    def protected_test(*args: Any, **kwargs: Any) -> None:
        problem = None
        with collect_output():
            try:
                test(*args, **kwargs)
            except ValueFoundError as error:
                problem = str(error)
            except (Exception, pytest.fail.Exception) as error:
                problem = describe(error)
        # The original error has been handled, so it is not attached to this one.
        if problem is not None:
            pytest.fail(problem, pytrace=False)

    return protected_test


# ---------- Fixtures ----------


@pytest.fixture(autouse=True)
def server(
    test_environment: None, monkeypatch: pytest.MonkeyPatch
) -> Iterator[FakePostgres]:
    """Use a fake server instead of port 5432 in every test of this file."""
    server = FakePostgres()
    monkeypatch.setenv("POSTGRES_PORT", str(server.port))
    # A value from this terminal would redirect the connections of the tests.
    monkeypatch.delenv("PGHOSTADDR", raising=False)
    yield server
    server.stop()


@pytest.fixture(autouse=True)
def protection(server: FakePostgres, monkeypatch: pytest.MonkeyPatch) -> PortProtection:
    """Block every other port, also after a test has restored the settings."""
    return allow_only_ports(monkeypatch, [server.port])


@pytest.fixture
def redirected_server(
    server: FakePostgres, monkeypatch: pytest.MonkeyPatch
) -> Iterator[FakePostgres]:
    """Redirect connections to a second server with the same port."""
    redirected = FakePostgres("127.0.0.2", server.port)
    monkeypatch.setenv("PGHOSTADDR", "127.0.0.2")
    yield redirected
    redirected.stop()


# ---------- Nested pytest sessions ----------

NESTED_TESTS = """
import pytest


@pytest.fixture
def failing_setup(action):
    action()


def test_error_in_setup(failing_setup):
    pass


def test_error_in_test(action):
    action()
"""

NESTED_FAILING_TEST = """
def test_dummy(action):
    action()
"""


class SharedAction:
    """Gives nested tests a function, so that their text contains no values."""

    def __init__(self, action: Callable[[], None]) -> None:
        self._action = action

    @pytest.fixture
    def action(self) -> Callable[[], None]:
        return self._action


def run_nested(
    pytester: pytest.Pytester, source: str, action: Callable[[], None]
) -> pytest.RunResult:
    """Run nested tests in this process, where the port protection is active."""
    pytester.makefile(".ini", pytest="[pytest]\n")
    pytester.makefile(".py", test_nested=source)
    return pytester.runpytest_inprocess(
        "-p", "no:cacheprovider", plugins=[SharedAction(action)]
    )


def complete_output(result: pytest.RunResult) -> str:
    return "\n".join(result.outlines + result.errlines)


# ---------- Accepted connections ----------

BOTH_DATABASES = pytest.mark.parametrize(
    "database_name",
    [
        pytest.param(ADMINISTRATIVE_DATABASE, id="administrative"),
        pytest.param(TEST_DATABASE, id="test"),
    ],
)


@BOTH_DATABASES
@pytest.mark.parametrize(
    "host",
    [pytest.param("127.0.0.1", id="address"), pytest.param("localhost", id="name")],
)
@hide_values
def test_correct_connection_is_accepted(
    database_name: str,
    host: str,
    server: FakePostgres,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("POSTGRES_HOST", host)
    server.database_name = database_name

    with open_connection(Settings(), database_name) as connection:
        assert connection.scalar(text("SELECT 1")) == "1"

    assert server.connection_count == 1


@hide_values
def test_connection_uses_a_transaction_and_not_autocommit(server: FakePostgres) -> None:
    server.database_name = TEST_DATABASE

    with open_connection(Settings(), TEST_DATABASE) as connection:
        connection.execute(text("SELECT 1"))
        assert connection.connection.driver_connection.autocommit is False

    assert ("SELECT 1", True) in server.commands


# ---------- Refused connections ----------


@dataclass
class Situation:
    """A test's servers, its patches and all values that must stay hidden."""

    server: FakePostgres
    request: pytest.FixtureRequest
    monkeypatch: pytest.MonkeyPatch
    database_name: str
    values: dict[str, str]
    contacted: FakePostgres = field(init=False)

    def __post_init__(self) -> None:
        self.contacted = self.server


@dataclass(frozen=True)
class Refusal:
    """One reason to refuse, and a part of the message that must explain it."""

    prepare: Callable[[Situation], None]
    message: str
    connects: bool


def leave_out_password(situation: Situation) -> None:
    situation.monkeypatch.delenv("POSTGRES_PASSWORD")


def configure_database(name: str) -> Callable[[Situation], None]:
    def prepare(situation: Situation) -> None:
        situation.monkeypatch.setenv("POSTGRES_DB", name)
        situation.values["rejected development database"] = name

    return prepare


def configure_host(host: str) -> Callable[[Situation], None]:
    def prepare(situation: Situation) -> None:
        situation.monkeypatch.setenv("POSTGRES_HOST", host)
        situation.values["rejected host"] = host

    return prepare


def report_database(name: str) -> Callable[[Situation], None]:
    def prepare(situation: Situation) -> None:
        situation.server.database_name = name
        situation.values["rejected database"] = name

    return prepare


def report_database_of_other_purpose(situation: Situation) -> None:
    is_test = situation.database_name == TEST_DATABASE
    report_database(ADMINISTRATIVE_DATABASE if is_test else TEST_DATABASE)(situation)


def redirect(situation: Situation) -> None:
    # Everything except the address is correct. The connection must be refused before
    # this second server is contacted.
    situation.contacted = situation.request.getfixturevalue("redirected_server")
    situation.contacted.database_name = situation.database_name
    situation.contacted.test_database_is_missing = True
    situation.values["redirected address"] = "127.0.0.2"


def report_address(address: str) -> Callable[[Situation], None]:
    def prepare(situation: Situation) -> None:
        situation.monkeypatch.setattr(
            psycopg.ConnectionInfo, "hostaddr", property(lambda info: address)
        )
        if address:
            situation.values["rejected address"] = address

    return prepare


def make_address_unreadable(situation: Situation) -> None:
    address = "203.0.113.7"

    def fail(info: psycopg.ConnectionInfo) -> str:
        raise psycopg.OperationalError(f"the connection to {address} is lost")

    situation.monkeypatch.setattr(psycopg.ConnectionInfo, "hostaddr", property(fail))
    situation.values["unreadable address"] = address


def make_address_unsupported(situation: Situation) -> None:
    class OldCapabilities:
        def has_hostaddr(self) -> bool:
            return False

    situation.monkeypatch.setattr(connection_checks, "capabilities", OldCapabilities())


def refuse_login(situation: Situation) -> None:
    situation.server.refuse_login = True


def stop_server(situation: Situation) -> None:
    situation.server.stop()


NAME_MESSAGE = "did not report the expected database name"
ADDRESS_MESSAGE = "does not use an approved local address"
CONNECTION_MESSAGE = "Could not connect to PostgreSQL"

REFUSALS = {
    "missing setting": Refusal(leave_out_password, "missing or invalid", False),
    "development database has the test name": Refusal(
        configure_database("subtrack_test"), "POSTGRES_DB", False
    ),
    "development database has the administrative name": Refusal(
        configure_database("postgres"), "POSTGRES_DB", False
    ),
    "other host": Refusal(
        configure_host("database.invented.example"), "POSTGRES_HOST", False
    ),
    "all addresses as host": Refusal(configure_host("0.0.0.0"), "POSTGRES_HOST", False),
    "host starts like a local address": Refusal(
        configure_host("127.0.0.1.example.com"), "POSTGRES_HOST", False
    ),
    "server reports the seed target": Refusal(
        report_database("subtrack"), NAME_MESSAGE, True
    ),
    "server reports an unknown database": Refusal(
        report_database("invented_other"), NAME_MESSAGE, True
    ),
    "server reports the database of the other purpose": Refusal(
        report_database_of_other_purpose, NAME_MESSAGE, True
    ),
    "redirected connection": Refusal(redirect, "PGHOSTADDR", False),
    "empty address": Refusal(report_address(""), ADDRESS_MESSAGE, True),
    "address of another computer": Refusal(
        report_address("203.0.113.7"), ADDRESS_MESSAGE, True
    ),
    "unusual form of a local address": Refusal(
        report_address("::ffff:127.0.0.1"), ADDRESS_MESSAGE, True
    ),
    "unreadable address": Refusal(make_address_unreadable, ADDRESS_MESSAGE, True),
    "unsupported address": Refusal(make_address_unsupported, ADDRESS_MESSAGE, True),
    "refused login": Refusal(refuse_login, CONNECTION_MESSAGE, True),
    "unreachable server": Refusal(stop_server, CONNECTION_MESSAGE, False),
}

ALL_REFUSALS = pytest.mark.parametrize(
    "refusal", [pytest.param(refusal, id=name) for name, refusal in REFUSALS.items()]
)


@pytest.fixture
def situation(
    database_name: str,
    server: FakePostgres,
    request: pytest.FixtureRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> Situation:
    """Use distinctive invented values. Without a refusal, everything is correct."""
    monkeypatch.setenv("POSTGRES_USER", "invented-owner")
    monkeypatch.setenv("POSTGRES_PASSWORD", "invented-secret")
    monkeypatch.setenv("POSTGRES_DB", "invented_development")
    server.database_name = database_name
    # Without the protection, the server would therefore receive CREATE DATABASE.
    server.test_database_is_missing = True
    values = {
        "username": "invented-owner",
        "password": "invented-secret",
        "development database": "invented_development",
        "host": "127.0.0.1",
        "port": str(server.port),
    }
    return Situation(server, request, monkeypatch, database_name, values)


def use_database(database_name: str) -> None:
    """Do what the test setup does with this database."""
    if database_name == ADMINISTRATIVE_DATABASE:
        create_test_database(load_settings())
    else:
        rebuild_test_database(load_settings())


def assert_nothing_was_changed(server: FakePostgres) -> None:
    for query, _ in server.commands:
        assert query.split()[0].upper() not in ("CREATE", "DROP")


@BOTH_DATABASES
@ALL_REFUSALS
@hide_values
def test_refusal_changes_nothing_and_reveals_nothing(
    refusal: Refusal, situation: Situation, monkeypatch: pytest.MonkeyPatch
) -> None:
    refusal.prepare(situation)
    own_modules = (connection_checks, safe_test_database)
    for module in own_modules:
        # Collect messages of every level from these two modules.
        monkeypatch.setattr(logging.getLogger(module.__name__), "level", logging.DEBUG)

    with collect_output() as collector:
        with pytest.raises(pytest.fail.Exception) as raised:
            use_database(situation.database_name)

    message = str(raised.value)
    assert refusal.message in message
    assert_no_values(message, situation.values, "message")
    assert raised.value.__cause__ is None
    assert raised.value.__context__ is None
    assert_no_values(collector.stream.getvalue(), situation.values, "log or output")
    own_files = [module.__file__ for module in own_modules]
    assert not [r for r in collector.records if r.pathname in own_files]

    assert (situation.contacted.connection_count > 0) is refusal.connects
    if situation.contacted is not situation.server:
        assert situation.server.connection_count == 0
    assert_nothing_was_changed(situation.contacted)


@pytest.mark.parametrize("database_name", [pytest.param(TEST_DATABASE, id="test")])
@ALL_REFUSALS
@hide_values
def test_refusal_is_displayed_without_values(
    refusal: Refusal, situation: Situation, pytester: pytest.Pytester
) -> None:
    refusal.prepare(situation)

    result = run_nested(
        pytester,
        NESTED_TESTS,
        functools.partial(use_database, situation.database_name),
    )

    result.assert_outcomes(failed=1, errors=1)
    reports = result.reprec.getreports("pytest_runtest_logreport")
    failed = {report.when: report.longreprtext for report in reports if report.failed}
    assert failed.keys() == {"setup", "call"}
    assert all(refusal.message in shown for shown in failed.values())
    assert_no_values(complete_output(result), situation.values, "displayed output")


@hide_values
def test_address_check_refuses_a_redirected_connection(
    server: FakePostgres, redirected_server: FakePostgres
) -> None:
    redirected_server.database_name = TEST_DATABASE
    # This engine skips the check of PGHOSTADDR, so the redirection takes effect.
    engine = database.create_database_engine(Settings())
    try:
        with engine.connect() as connection:
            with pytest.raises(ConnectionCheckError, match=ADDRESS_MESSAGE):
                connection_checks.check_connection(connection, TEST_DATABASE)
    finally:
        engine.dispose()

    assert redirected_server.connection_count == 1
    assert server.connection_count == 0


@hide_values
def test_localhost_is_not_looked_up(
    server: FakePostgres, monkeypatch: pytest.MonkeyPatch
) -> None:
    server.database_name = TEST_DATABASE
    monkeypatch.setenv("POSTGRES_HOST", "localhost")
    lookups = []

    def record_lookup(*args: Any, **kwargs: Any) -> None:
        lookups.append(args)
        raise OSError("This test allows no lookup.")

    monkeypatch.setattr(socket, "getaddrinfo", record_lookup)

    with open_connection(Settings(), TEST_DATABASE):
        pass

    assert lookups == []
    assert server.connection_count == 1


@hide_values
def test_only_the_two_fixed_databases_can_be_opened(server: FakePostgres) -> None:
    with pytest.raises(pytest.fail.Exception, match="own two databases"):
        with open_connection(Settings(), "subtrack"):
            pass

    assert server.connection_count == 0


@hide_values
def test_rebuild_refuses_a_connection_to_another_database(server: FakePostgres) -> None:
    server.database_name = ADMINISTRATIVE_DATABASE

    with open_connection(Settings(), ADMINISTRATIVE_DATABASE) as connection:
        with pytest.raises(pytest.fail.Exception, match=NAME_MESSAGE):
            rebuild(connection)

    assert_nothing_was_changed(server)


# ---------- Engine for code that saves its own changes ----------


@hide_values
def test_engine_checks_every_use_of_a_connection(server: FakePostgres) -> None:
    server.database_name = TEST_DATABASE

    with open_test_engine(Settings()) as engine:
        for _ in range(2):
            with engine.connect() as connection:
                connection.execute(text("SELECT 2"))

    expected = ["SELECT current_database()", "SELECT 2"]
    queries = [query for query, _ in server.commands if query in expected]
    assert queries == expected * 2
    # The second use got the same connection from the pool.
    assert server.connection_count == 1


@hide_values
def test_engine_refuses_another_database(server: FakePostgres) -> None:
    server.database_name = "subtrack"

    with open_test_engine(Settings()) as engine:
        with pytest.raises(pytest.fail.Exception, match=NAME_MESSAGE):
            engine.connect()

    assert_nothing_was_changed(server)


@hide_values
def test_engine_refuses_another_host_before_connecting(
    server: FakePostgres, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("POSTGRES_HOST", "db.example.com")

    with pytest.raises(pytest.fail.Exception, match="not an approved local host"):
        with open_test_engine(Settings()):
            pass

    assert server.connection_count == 0


# ---------- Creating the test database ----------


@hide_values
def test_missing_test_database_is_created_after_the_checks(
    server: FakePostgres,
) -> None:
    server.database_name = ADMINISTRATIVE_DATABASE
    server.test_database_is_missing = True

    create_test_database(Settings())

    queries = [query for query, _ in server.commands]
    created = [item for item in server.commands if item[0].startswith("CREATE")]
    assert created == [("CREATE DATABASE subtrack_test", False)]
    assert queries.index("SELECT current_database()") < queries.index(created[0][0])

    # The server needs a moment to notice that the connection was closed.
    deadline = time.monotonic() + 5
    while server.open_connection_count and time.monotonic() < deadline:
        time.sleep(0.01)
    assert server.connection_count == 1
    assert server.open_connection_count == 0


@hide_values
def test_existing_test_database_is_not_created_again(server: FakePostgres) -> None:
    server.database_name = ADMINISTRATIVE_DATABASE

    create_test_database(Settings())

    assert_nothing_was_changed(server)


# ---------- Alembic ----------


@hide_values
def test_alembic_uses_the_supplied_connection_and_not_the_settings(
    server: FakePostgres, monkeypatch: pytest.MonkeyPatch
) -> None:
    server.database_name = TEST_DATABASE
    unwanted_calls = []

    with open_connection(Settings(), TEST_DATABASE) as connection:
        # env.py imports both names again each time Alembic runs it.
        monkeypatch.setattr(config, "Settings", lambda: unwanted_calls.append(1))
        monkeypatch.setattr(
            database, "create_database_engine", lambda _: unwanted_calls.append(1)
        )
        commands_before = len(server.commands)
        command.current(alembic_config(connection))  # This command only reads.
        assert len(server.commands) > commands_before

    assert unwanted_calls == []
    assert server.connection_count == 1


# ---------- Protection against the real port ----------


class RecorderReached(Exception):
    """The next step after the protection was reached. No connection was opened."""


class ConnectionRecorder:
    """Counts attempts instead of opening a connection."""

    def __init__(self) -> None:
        self.call_count = 0

    def connect_start(self, conninfo: bytes) -> None:
        self.call_count += 1
        raise RecorderReached


def replace_real_connection(monkeypatch: pytest.MonkeyPatch) -> ConnectionRecorder:
    """Make it impossible to open a connection, even if the protection is broken."""
    recorder = ConnectionRecorder()
    monkeypatch.setattr(pq, "PGconn", recorder)
    # Psycopg reads the name from this module when it connects.
    assert generators.pq.PGconn is recorder
    return recorder


def find_active_protection() -> PortProtection:
    """Return the active protection without starting it.

    The tests must not request the fixture by name. Otherwise, they would also pass
    if it no longer started automatically.
    """
    protection = getattr(generators.connect_start, "__self__", None)
    assert isinstance(protection, PortProtection)
    return protection


def connection_details(port: int | None) -> dict[str, Any]:
    return {
        "host": TEST_ENVIRONMENT["POSTGRES_HOST"],
        "port": port,
        "user": TEST_ENVIRONMENT["POSTGRES_USER"],
        "password": TEST_ENVIRONMENT["POSTGRES_PASSWORD"],
    }


def connect_with_application_engine(port: int) -> None:
    settings = Settings()
    assert settings.postgres_port == port
    database.create_database_engine(settings).connect()


def connect_with_plain_engine(port: int | None) -> None:
    details = connection_details(port)
    details["username"] = details.pop("user")
    create_engine(URL.create("postgresql+psycopg", **details)).connect()


def connect_with_psycopg(port: int | None) -> None:
    psycopg.connect(**connection_details(port))


def connect_with_async_psycopg(port: int | None) -> None:
    # Psycopg refuses the standard event loop of Windows.
    asyncio.run(
        psycopg.AsyncConnection.connect(**connection_details(port)),
        loop_factory=asyncio.SelectorEventLoop,
    )


WAYS_WITH_OPTIONAL_PORT = (
    connect_with_plain_engine,
    connect_with_psycopg,
    connect_with_async_psycopg,
)
ALL_WAYS = (connect_with_application_engine, *WAYS_WITH_OPTIONAL_PORT)


def restore_invented_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Undo the change of the port, so that the settings contain 5432 again."""
    for name, value in TEST_ENVIRONMENT.items():
        monkeypatch.setenv(name, value)
    assert Settings().postgres_port == STANDARD_PORT


@hide_values
def test_only_the_fake_server_port_can_be_reached(
    server: FakePostgres, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The order is part of the protection. If one step fails, the test stops.

    # Step 1: From here on, no connection can be opened at all.
    recorder = replace_real_connection(monkeypatch)
    protection = find_active_protection()

    # Step 2: All four ways reach the recorder with the port of the fake server.
    for expected_count, connect in enumerate(ALL_WAYS, start=1):
        with pytest.raises(RecorderReached):
            connect(server.port)
        assert recorder.call_count == expected_count
    assert protection.blocked_count == 0
    assert server.connection_count == 0

    # Step 3: Only now try other ports. All must be blocked before the recorder.
    restore_invented_settings(monkeypatch)
    for port in (STANDARD_PORT, OTHER_PORT):
        monkeypatch.setenv("POSTGRES_PORT", str(port))
        for connect in ALL_WAYS:
            with pytest.raises(PortNotAllowedError):
                connect(port)
    for connect in WAYS_WITH_OPTIONAL_PORT:
        with pytest.raises(PortNotAllowedError):
            connect(None)
    attempts = 2 * len(ALL_WAYS) + len(WAYS_WITH_OPTIONAL_PORT)
    assert protection.blocked_count == attempts
    assert recorder.call_count == len(ALL_WAYS)

    # Step 4: The settings refuse a missing port before a connection is attempted.
    monkeypatch.delenv("POSTGRES_PORT")
    with pytest.raises(ValidationError, match="postgres_port"):
        connect_with_application_engine(STANDARD_PORT)
    assert protection.blocked_count == attempts
    assert recorder.call_count == len(ALL_WAYS)
    assert server.connection_count == 0


@hide_values
def test_protection_stays_active_in_nested_session(
    server: FakePostgres,
    monkeypatch: pytest.MonkeyPatch,
    pytester: pytest.Pytester,
) -> None:
    # The order is part of the protection. If one step fails, the test stops.
    recorder = replace_real_connection(monkeypatch)
    protection = find_active_protection()
    active_protection = generators.connect_start

    def run_session(port: int) -> None:
        result = run_nested(
            pytester,
            NESTED_TESTS,
            functools.partial(connect_with_application_engine, port),
        )
        result.assert_outcomes(failed=1, errors=1)
        assert generators.connect_start is active_protection
        assert pq.PGconn is recorder
        assert server.connection_count == 0

    # Step 1: The port of the fake server reaches the recorder.
    run_session(server.port)
    assert recorder.call_count == 2
    assert protection.blocked_count == 0

    # Step 2: Only now try port 5432, which must be blocked before the recorder.
    restore_invented_settings(monkeypatch)
    run_session(STANDARD_PORT)
    assert protection.blocked_count == 2
    assert recorder.call_count == 2


# ---------- Output of failing tests ----------


@hide_values
def test_failed_check_shows_only_labels(pytester: pytest.Pytester) -> None:
    places = ("message", "earlier error", "argument", "log", "printed output")
    values = {place: f"invented-{number}" for number, place in enumerate(places)}

    def fail_everywhere(argument: str) -> None:
        print(values["printed output"])
        logging.getLogger("invented").error(values["log"])
        try:
            raise ValueError(values["earlier error"])
        except ValueError as error:
            raise RuntimeError(values["message"]) from error

    action = functools.partial(fail_everywhere, values["argument"])

    # Without the wrapper, the helper must find every value.
    unprotected = run_nested(pytester, NESTED_FAILING_TEST, action)
    unprotected.assert_outcomes(failed=1)
    assert find_values(complete_output(unprotected), values) == list(places)

    # With the wrapper, only the type and the line of the error remain.
    protected = run_nested(pytester, NESTED_FAILING_TEST, hide_values(action))
    protected.assert_outcomes(failed=1)
    assert "RuntimeError in test_connection_checks.py" in complete_output(protected)
    assert_no_values(complete_output(protected), values, "displayed output")
