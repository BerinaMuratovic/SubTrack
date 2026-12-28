"""Tests the complete seed command with fake servers, without PostgreSQL.

CommandTests contains the situations that apply to both commands. The migration
command uses it in test_migrate_development.py.
"""

import io
import logging
import os
import socket
import sys
import warnings
from collections.abc import Callable, Iterator
from contextlib import contextmanager, redirect_stdout
from dataclasses import dataclass
from typing import Any

import psycopg
import pytest
from psycopg.pq import TransactionStatus
from sqlalchemy import Connection, text

from app import seed
from app.database import LimitedConnection
from tests.conftest import TEST_ENVIRONMENT
from tests.fake_postgres import FakePostgres, allow_only_ports
from tests.test_connection_checks import (
    ADDRESS_MESSAGE,
    CONNECTION_MESSAGE,
    NAME_MESSAGE,
    OTHER_PORT,
    STANDARD_PORT,
    OutputCollector,
    Refusal,
    Situation,
    assert_no_values,
    collect_output,
    configure_database,
    configure_host,
    find_active_protection,
    find_values,
    leave_out_password,
    make_address_unreadable,
    make_address_unsupported,
    refuse_login,
    replace_real_connection,
    report_address,
    report_database,
)

NAME_REFUSAL = (
    "Refused: POSTGRES_DB is not the approved database name. Nothing was changed.\n"
)
UNDONE = "Everything was undone."
UNCERTAIN = "The result is uncertain"
SAVED = "The changes were saved, but the command did not finish normally"

# The replaced change sends this query, so its position is visible on the server.
CHANGE_QUERY = "SELECT 'the change'"

# Must never appear in the output. All are invented.
HIDDEN_VALUES = {
    "username": "invented-owner",
    "password": "invented-secret",
    "host": "database.invented.example",
    "port": "54321",
    "database": "invented_database",
    "error text": "invented failure",
}
HIDDEN_TEXT = " ".join(HIDDEN_VALUES.values())


# ---------- Tools for both commands ----------


@contextmanager
def only_fake_server(monkeypatch: pytest.MonkeyPatch) -> Iterator[FakePostgres]:
    """Start a fake server and use its port instead of 5432."""
    server = FakePostgres()
    server.database_name = "subtrack"
    monkeypatch.setenv("POSTGRES_DB", "subtrack")
    monkeypatch.setenv("POSTGRES_PORT", str(server.port))
    for name in list(os.environ):
        if name.startswith("PG"):
            monkeypatch.delenv(name)
    yield server
    server.stop()


@dataclass
class Result:
    exit_code: int
    output: str


def run(main: Callable[[], int]) -> Result:
    """Run the complete command and collect everything that it shows."""
    with collect_output() as collector:
        exit_code = main()
    return Result(exit_code, collector.stream.getvalue())


def assert_failure(result: Result, outcome: str) -> None:
    """Confirm that the message describes exactly this one outcome."""
    assert result.exit_code == 1
    found = [text for text in (UNDONE, UNCERTAIN, SAVED) if text in result.output]
    assert found == [outcome]


class Change:
    """Stands in for adding the rows or for the migration, and records its calls."""

    def __init__(self) -> None:
        self.connections: list[Connection] = []
        # Psycopg's own connection. SQLAlchemy may give it up after an error.
        self.driver: Any = None
        # What happens at the end of the change.
        self.action: Callable[[], None] = lambda: None

    def __call__(self, connection: Connection) -> None:
        self.connections.append(connection)
        self.driver = connection.connection.driver_connection
        connection.execute(text(CHANGE_QUERY))
        self.action()


def queries(server: FakePostgres) -> list[str]:
    return [query for query, _ in server.commands]


def queries_after_change(server: FakePostgres) -> list[str]:
    """Leave out earlier queries. SQLAlchemy itself sends a ROLLBACK at the start."""
    received = queries(server)
    return received[received.index(CHANGE_QUERY) + 1 :]


def report_status(monkeypatch: pytest.MonkeyPatch, status: TransactionStatus) -> None:
    """Replace only the reported state. The real transaction does not change."""
    monkeypatch.setattr(
        psycopg.ConnectionInfo, "transaction_status", property(lambda info: status)
    )


def replace_commit(
    monkeypatch: pytest.MonkeyPatch, commit: Callable[[LimitedConnection], None]
) -> None:
    monkeypatch.setattr(LimitedConnection, "commit", commit)


def act_while_closing(
    monkeypatch: pytest.MonkeyPatch, action: Callable[[], None]
) -> None:
    """Close the connection normally and then do something else, such as failing."""
    close = Connection.close

    def close_and_act(connection: Connection) -> None:
        close(connection)
        action()

    monkeypatch.setattr(Connection, "close", close_and_act)


def raise_error(error: BaseException) -> Callable[[], None]:
    def action() -> None:
        raise error

    return action


class BrokenOutput(io.StringIO):
    def write(self, text: str) -> int:
        raise OSError(HIDDEN_TEXT)


# ---------- Sources of library messages ----------


def log_hidden_values(name: str, level: int = logging.ERROR) -> None:
    """Log the values as text, as an argument and in a traceback."""
    try:
        raise RuntimeError(HIDDEN_TEXT)
    except RuntimeError:
        logging.getLogger(name).log(
            level, f"{HIDDEN_TEXT} %s", HIDDEN_TEXT, exc_info=True
        )


def warn_with_hidden_values() -> None:
    warnings.warn_explicit(HIDDEN_TEXT, UserWarning, "invented.py", 1)


class FailsDuringCleanup:
    def __del__(self) -> None:
        raise RuntimeError(HIDDEN_TEXT)


def fail_during_cleanup() -> None:
    # Nothing keeps this object, so Python removes it immediately.
    FailsDuringCleanup()


def show_warning_like_python(
    message: Warning | str,
    category: type[Warning],
    filename: str,
    lineno: int,
    file: Any = None,
    line: str | None = None,
) -> None:
    shown = warnings.formatwarning(message, category, filename, lineno, line)
    print(shown, file=sys.stderr)


# Each source with the note that must appear instead of its message.
SOURCES: dict[str, tuple[Callable[[], None], str]] = {
    "warning": (
        warn_with_hidden_values,
        "Note: Python reported a warning (UserWarning).",
    ),
    "memory cleanup": (
        fail_during_cleanup,
        "Note: Python reported an error (RuntimeError).",
    ),
}
for library in seed.PROTECTED_LOGGERS:
    for logger_name in (library, f"{library}.invented"):
        SOURCES[logger_name] = (
            lambda name=logger_name: log_hidden_values(name),
            f"Note: {library} reported an error (RuntimeError).",
        )


@dataclass
class ChildLogger:
    """A logger below a protected one, with its own handler."""

    logger: logging.Logger
    handler: OutputCollector


def prepare_child(
    monkeypatch: pytest.MonkeyPatch, name: str, propagate: bool
) -> ChildLogger:
    logger = logging.getLogger(name)
    handler = OutputCollector()
    monkeypatch.setattr(logger, "handlers", [handler])
    monkeypatch.setattr(logger, "propagate", propagate)
    return ChildLogger(logger, handler)


class InterruptingLogger(logging.Logger):
    """Interrupts the setup of the protection once, as Ctrl+C would."""

    armed = False

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "propagate" and self.armed:
            self.armed = False
            raise KeyboardInterrupt
        super().__setattr__(name, value)


def read_configuration() -> dict[str, Any]:
    """Describe everything that the protection must leave unchanged."""
    prefixes = tuple(f"{name}." for name in seed.PROTECTED_LOGGERS)
    loggers = {
        name: (list(logger.handlers), logger.propagate, logger.level)
        for name, logger in logging.root.manager.loggerDict.items()
        if isinstance(logger, logging.Logger)
        and (name in seed.PROTECTED_LOGGERS or name.startswith(prefixes))
    }
    return {
        **loggers,
        "warnings.showwarning": warnings.showwarning,
        "warnings.filters": list(warnings.filters),
        "sys.unraisablehook": sys.unraisablehook,
    }


# ---------- Refusals ----------


def set_variable(name: str, value: str) -> Callable[[Situation], None]:
    def prepare(situation: Situation) -> None:
        situation.monkeypatch.setenv(name, value)
        situation.values[f"value of {name}"] = value

    return prepare


def stop_server(situation: Situation) -> None:
    situation.server.stop()


REFUSALS = {
    "missing setting": Refusal(leave_out_password, "missing or invalid", False),
    "name of the test database": Refusal(
        configure_database("subtrack_test"), NAME_REFUSAL, False
    ),
    "name with capitals": Refusal(configure_database("SubTrack"), NAME_REFUSAL, False),
    "all addresses as host": Refusal(configure_host("0.0.0.0"), "POSTGRES_HOST", False),
    "host starts like a local address": Refusal(
        configure_host("127.0.0.1.example.com"), "POSTGRES_HOST", False
    ),
    "local PGHOSTADDR": Refusal(
        set_variable("PGHOSTADDR", "127.0.0.1"), "PGHOSTADDR", False
    ),
    "PGOPTIONS": Refusal(
        set_variable("PGOPTIONS", "invented-options"), "PGOPTIONS", False
    ),
    "PGSERVICE": Refusal(
        set_variable("PGSERVICE", "invented-service"), "PGSERVICE", False
    ),
    "server reports another database": Refusal(
        report_database("invented_other"), NAME_MESSAGE, True
    ),
    "empty address": Refusal(report_address(""), ADDRESS_MESSAGE, True),
    "address of another computer": Refusal(
        report_address("203.0.113.7"), ADDRESS_MESSAGE, True
    ),
    "unreadable address": Refusal(make_address_unreadable, ADDRESS_MESSAGE, True),
    "unsupported address": Refusal(make_address_unsupported, ADDRESS_MESSAGE, True),
    "refused login": Refusal(refuse_login, CONNECTION_MESSAGE, True),
    "unreachable server": Refusal(stop_server, CONNECTION_MESSAGE, False),
}


class CommandTests:
    """The situations for both commands. Each file adds the two missing parts."""

    # The step that a failure message names, if there is one.
    step = ""

    def main(self) -> int:
        raise NotImplementedError

    def replace_change(
        self, monkeypatch: pytest.MonkeyPatch, change: Callable[[Connection], None]
    ) -> None:
        raise NotImplementedError

    @pytest.fixture
    def change(self, monkeypatch: pytest.MonkeyPatch) -> Change:
        change = Change()
        self.replace_change(monkeypatch, change)
        return change

    # ----- Target -----

    @pytest.mark.parametrize("host", ["127.0.0.1", "localhost"])
    def test_approved_target_is_changed_and_committed_once(
        self,
        host: str,
        change: Change,
        server: FakePostgres,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv("POSTGRES_HOST", host)
        lookups = []

        def record_lookup(*args: Any, **kwargs: Any) -> None:
            lookups.append(args)
            raise OSError("This test allows no lookup.")

        monkeypatch.setattr(socket, "getaddrinfo", record_lookup)

        result = run(self.main)

        assert result.exit_code == 0
        assert lookups == []
        # Only one connection exists, so the checked one was also changed.
        assert server.connection_count == 1
        assert len(change.connections) == 1
        received = queries(server)
        checked = received.index("SELECT current_database()")
        assert checked < received.index(CHANGE_QUERY)
        assert queries_after_change(server) == ["COMMIT"]
        assert server.commands[-1] == ("COMMIT", True)

    @pytest.mark.parametrize(
        "refusal",
        [pytest.param(refusal, id=name) for name, refusal in REFUSALS.items()],
    )
    def test_wrong_target_is_refused(
        self,
        refusal: Refusal,
        change: Change,
        server: FakePostgres,
        request: pytest.FixtureRequest,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        values = {
            "username": TEST_ENVIRONMENT["POSTGRES_USER"],
            "password": TEST_ENVIRONMENT["POSTGRES_PASSWORD"],
            "address": "127.0.0.1",
            "port": str(server.port),
        }
        refusal.prepare(Situation(server, request, monkeypatch, "subtrack", values))

        result = run(self.main)

        assert result.exit_code == 1
        assert result.output.startswith("Refused: ")
        assert refusal.message in result.output
        assert_no_values(result.output, values, "output")
        if refusal.message == NAME_REFUSAL:
            assert result.output == NAME_REFUSAL
        assert (server.connection_count > 0) is refusal.connects
        assert change.connections == []
        assert "COMMIT" not in queries(server)

    def test_checks_have_a_fixed_order(
        self, change: Change, server: FakePostgres, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("POSTGRES_DB", "invented_other")
        monkeypatch.setenv("POSTGRES_HOST", "database.invented.example")
        monkeypatch.setenv("PGOPTIONS", "invented-options")
        assert run(self.main) == Result(1, NAME_REFUSAL)

        monkeypatch.setenv("POSTGRES_DB", "subtrack")
        result = run(self.main)
        assert "POSTGRES_HOST" in result.output
        assert "PGOPTIONS" not in result.output

        monkeypatch.setenv("POSTGRES_HOST", "127.0.0.1")
        assert "PGOPTIONS" in run(self.main).output

        assert change.connections == []
        assert server.connection_count == 0

    def test_environment_cannot_change_the_approved_target(
        self, change: Change, server: FakePostgres, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # The settings and the server agree on another database.
        monkeypatch.setenv("POSTGRES_DB", "invented_other")
        server.database_name = "invented_other"

        assert run(self.main) == Result(1, NAME_REFUSAL)
        assert change.connections == []
        assert server.connection_count == 0

    @pytest.mark.parametrize("variable_is_refused", [True, False])
    def test_redirected_connection_is_refused(
        self,
        variable_is_refused: bool,
        change: Change,
        server: FakePostgres,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        if not variable_is_refused:
            # The address check must also work alone.
            monkeypatch.setattr(seed, "check_environment", lambda: None)
        redirected = FakePostgres("127.0.0.2", server.port)
        redirected.database_name = "subtrack"
        try:
            monkeypatch.setenv("PGHOSTADDR", "127.0.0.2")
            result = run(self.main)
        finally:
            redirected.stop()

        assert result.exit_code == 1
        expected = "PGHOSTADDR" if variable_is_refused else ADDRESS_MESSAGE
        assert expected in result.output
        assert "127.0.0.2" not in result.output
        assert redirected.connection_count == (0 if variable_is_refused else 1)
        assert server.connection_count == 0
        assert change.connections == []
        assert "COMMIT" not in queries(redirected)

    def test_no_other_server_is_tried(
        self, change: Change, server: FakePostgres
    ) -> None:
        other = FakePostgres()
        other.database_name = "subtrack"
        try:
            server.stop()
            result = run(self.main)
        finally:
            other.stop()

        assert result.exit_code == 1
        assert CONNECTION_MESSAGE in result.output
        assert other.connection_count == 0
        assert change.connections == []

    # ----- Failures before the commit -----

    @pytest.mark.parametrize("error", [RuntimeError(HIDDEN_TEXT), KeyboardInterrupt()])
    def test_failed_change_is_rolled_back(
        self, error: BaseException, change: Change, server: FakePostgres
    ) -> None:
        change.action = raise_error(error)

        result = run(self.main)

        assert_failure(result, UNDONE)
        assert f"Failed{self.step} ({type(error).__name__})." in result.output
        assert queries_after_change(server) == ["ROLLBACK"]

    def test_connection_lost_during_the_change(
        self, change: Change, server: FakePostgres
    ) -> None:
        def lose_connection() -> None:
            server.disconnect_clients()
            change.connections[0].execute(text("SELECT 1"))

        change.action = lose_connection

        assert_failure(run(self.main), UNDONE)
        assert "COMMIT" not in queries(server)
        assert server.connection_count == 1

    @pytest.mark.parametrize(
        ("status", "outcome"),
        [
            (TransactionStatus.INERROR, UNDONE),
            (TransactionStatus.UNKNOWN, UNDONE),
            (TransactionStatus.IDLE, UNCERTAIN),
            (TransactionStatus.ACTIVE, UNCERTAIN),
        ],
    )
    def test_commit_needs_an_open_transaction_in_psycopg(
        self,
        status: TransactionStatus,
        outcome: str,
        change: Change,
        server: FakePostgres,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        change.action = lambda: report_status(monkeypatch, status)

        assert_failure(run(self.main), outcome)
        assert queries_after_change(server) == ["ROLLBACK"]

    def test_commit_needs_an_open_transaction_in_sqlalchemy(
        self, change: Change, server: FakePostgres, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        change.action = lambda: monkeypatch.setattr(
            Connection, "in_transaction", lambda connection: False
        )

        assert_failure(run(self.main), UNCERTAIN)
        assert queries_after_change(server) == ["ROLLBACK"]

    # ----- Failures during and after the commit -----

    def test_connection_lost_without_being_noticed(
        self, change: Change, server: FakePostgres
    ) -> None:
        states = []

        def lose_connection() -> None:
            server.disconnect_clients()
            states.append(change.driver.info.transaction_status)

        change.action = lose_connection

        assert_failure(run(self.main), UNCERTAIN)
        assert states == [TransactionStatus.INTRANS]
        assert "COMMIT" not in queries(server)
        assert server.connection_count == 1

    def test_connection_lost_during_the_commit(
        self, change: Change, server: FakePostgres
    ) -> None:
        server.close_on_commit = True

        assert_failure(run(self.main), UNCERTAIN)
        assert change.driver.info.transaction_status == TransactionStatus.UNKNOWN
        assert queries_after_change(server) == ["COMMIT"]
        assert server.connection_count == 1

    @pytest.mark.parametrize(
        "status",
        [TransactionStatus.UNKNOWN, TransactionStatus.INERROR, TransactionStatus.IDLE],
    )
    @pytest.mark.parametrize(
        "error", [psycopg.OperationalError(HIDDEN_TEXT), KeyboardInterrupt()]
    )
    def test_later_state_does_not_change_an_uncertain_result(
        self,
        error: BaseException,
        status: TransactionStatus,
        change: Change,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        def fail(connection: LimitedConnection) -> None:
            report_status(monkeypatch, status)
            raise error

        replace_commit(monkeypatch, fail)
        # A rollback without an error proves nothing.
        monkeypatch.setattr(LimitedConnection, "rollback", lambda connection: None)

        result = run(self.main)

        assert_failure(result, UNCERTAIN)
        assert_no_values(result.output, HIDDEN_VALUES, "output")

    def test_ctrl_c_before_commit_is_sent(
        self, change: Change, server: FakePostgres, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def interrupt(connection: LimitedConnection) -> None:
            raise KeyboardInterrupt

        replace_commit(monkeypatch, interrupt)

        assert_failure(run(self.main), UNCERTAIN)
        assert "COMMIT" not in queries(server)

    def test_ctrl_c_before_the_confirmation_is_remembered(
        self, change: Change, server: FakePostgres, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        commit = LimitedConnection.commit

        def commit_and_interrupt(connection: LimitedConnection) -> None:
            commit(connection)
            raise KeyboardInterrupt

        replace_commit(monkeypatch, commit_and_interrupt)

        assert_failure(run(self.main), UNCERTAIN)
        assert queries_after_change(server) == ["COMMIT"]

    @pytest.mark.parametrize("error", [RuntimeError(HIDDEN_TEXT), KeyboardInterrupt()])
    def test_error_while_closing_after_the_commit(
        self,
        error: BaseException,
        change: Change,
        server: FakePostgres,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        act_while_closing(monkeypatch, raise_error(error))

        result = run(self.main)

        assert_failure(result, SAVED)
        assert type(error).__name__ in result.output
        assert_no_values(result.output, HIDDEN_VALUES, "output")
        assert queries_after_change(server) == ["COMMIT"]

    def test_error_while_reporting_uses_the_error_output(
        self, change: Change, server: FakePostgres
    ) -> None:
        with collect_output() as collector, redirect_stdout(BrokenOutput()):
            exit_code = self.main()

        result = Result(exit_code, collector.stream.getvalue())
        assert_failure(result, SAVED)
        assert_no_values(result.output, HIDDEN_VALUES, "output")
        assert queries_after_change(server) == ["COMMIT"]

    # ----- Safe output -----

    def test_raw_error_is_not_shown(self, change: Change) -> None:
        def fail() -> None:
            raise RuntimeError(HIDDEN_TEXT) from ValueError(HIDDEN_TEXT)

        change.action = fail

        result = run(self.main)

        assert_failure(result, UNDONE)
        assert "(RuntimeError)" in result.output
        assert "Traceback" not in result.output
        assert_no_values(result.output, HIDDEN_VALUES, "output")

    def test_real_message_of_sqlalchemy(
        self, change: Change, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        close = LimitedConnection.close

        def close_and_fail(connection: LimitedConnection) -> None:
            close(connection)
            raise psycopg.OperationalError(HIDDEN_TEXT)

        change.action = lambda: monkeypatch.setattr(
            LimitedConnection, "close", close_and_fail
        )

        result = run(self.main)

        # SQLAlchemy only logs this error, so the command would not notice it otherwise.
        assert_failure(result, SAVED)
        assert "Note: sqlalchemy reported an error (OperationalError)." in result.output
        assert_no_values(result.output, HIDDEN_VALUES, "output")

    def test_real_message_of_psycopg(
        self, change: Change, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def fail(connection: LimitedConnection, **kwargs: Any) -> None:
            raise psycopg.OperationalError(HIDDEN_TEXT)

        monkeypatch.setattr(LimitedConnection, "cancel_safe", fail)
        # Psycopg calls this after Ctrl+C and logs a warning if it fails.
        change.action = lambda: change.driver._try_cancel()

        result = run(self.main)

        assert result.exit_code == 0
        assert "Note: psycopg reported a warning (OperationalError)." in result.output
        assert_no_values(result.output, HIDDEN_VALUES, "output")

    @pytest.mark.parametrize(
        ("report", "note"),
        [pytest.param(*source, id=name) for name, source in SOURCES.items()],
    )
    def test_library_message_becomes_a_safe_note(
        self,
        report: Callable[[], None],
        note: str,
        change: Change,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        # pytest replaces these two functions. Here, they print as usual again.
        monkeypatch.setattr(warnings, "showwarning", show_warning_like_python)
        monkeypatch.setattr(sys, "unraisablehook", sys.__unraisablehook__)

        # Without the protection, every value is visible.
        with collect_output() as collector:
            report()
        unprotected = collector.stream.getvalue()
        assert find_values(unprotected, HIDDEN_VALUES) == list(HIDDEN_VALUES)

        change.action = report
        result = run(self.main)

        # A message before the commit is only information.
        assert result.exit_code == 0
        assert result.output.count("Note: ") == 1
        assert note in result.output
        assert_no_values(result.output, HIDDEN_VALUES, "output")

    @pytest.mark.parametrize("propagate", [True, False])
    @pytest.mark.parametrize("library", seed.PROTECTED_LOGGERS)
    def test_existing_handlers_receive_nothing(
        self,
        library: str,
        propagate: bool,
        change: Change,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        child = prepare_child(monkeypatch, f"{library}.invented", propagate)
        parent = prepare_child(monkeypatch, library, True)

        def log() -> None:
            log_hidden_values(f"{library}.invented")
            logging.getLogger("invented").error("message of another logger")

        change.action = log

        # The handler of the root logger writes into the same output.
        result = run(self.main)

        assert result.exit_code == 0
        assert child.handler.records == []
        assert parent.handler.records == []
        assert result.output.count("Note: ") == 1
        assert f"Note: {library} reported an error (RuntimeError)." in result.output
        assert_no_values(result.output, HIDDEN_VALUES, "output")
        assert "message of another logger" in result.output
        assert child.logger.handlers == [child.handler]
        assert child.logger.propagate is propagate

    @pytest.mark.parametrize("level", [logging.WARNING, logging.ERROR])
    def test_library_message_after_the_commit(
        self, level: int, change: Change, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        act_while_closing(monkeypatch, lambda: log_hidden_values("sqlalchemy", level))

        result = run(self.main)

        assert_failure(result, SAVED)
        assert "Note: sqlalchemy reported" in result.output
        assert_no_values(result.output, HIDDEN_VALUES, "output")

    @pytest.mark.parametrize("during_commit", [False, True])
    def test_library_message_does_not_change_a_failure(
        self, during_commit: bool, change: Change, server: FakePostgres
    ) -> None:
        server.close_on_commit = during_commit

        def log_and_fail() -> None:
            log_hidden_values("sqlalchemy")
            if not during_commit:
                raise RuntimeError

        change.action = log_and_fail

        result = run(self.main)

        assert_failure(result, UNCERTAIN if during_commit else UNDONE)
        assert "Note: sqlalchemy reported an error" in result.output

    @pytest.mark.parametrize("after_commit", [False, True])
    def test_failure_of_the_collector(
        self, after_commit: bool, change: Change, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def fail(record: logging.LogRecord) -> str:
            raise RuntimeError(HIDDEN_TEXT)

        monkeypatch.setattr(seed, "describe_record", fail)
        if after_commit:
            act_while_closing(monkeypatch, lambda: log_hidden_values("sqlalchemy"))
        else:
            change.action = lambda: log_hidden_values("sqlalchemy")

        result = run(self.main)

        assert result.exit_code == (1 if after_commit else 0)
        assert (SAVED in result.output) is after_commit
        assert result.output.count("Note: ") == 1
        assert seed.UNPROCESSED_NOTE in result.output
        assert_no_values(result.output, HIDDEN_VALUES, "output")

    @pytest.mark.parametrize("error", [None, RuntimeError(), KeyboardInterrupt()])
    def test_configuration_is_restored(
        self,
        error: BaseException | None,
        change: Change,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        prepare_child(monkeypatch, "sqlalchemy.invented", True)
        prepare_child(monkeypatch, "psycopg.invented", False)
        if error is not None:
            change.action = raise_error(error)
        before = read_configuration()

        result = run(self.main)

        assert result.exit_code == (0 if error is None else 1)
        after = read_configuration()
        # Libraries may create further loggers while the command is running.
        assert {name: after[name] for name in before} == before

    def test_configuration_is_restored_after_an_interrupted_setup(
        self, change: Change, server: FakePostgres, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        prepare_child(monkeypatch, "sqlalchemy.invented", True)
        prepare_child(monkeypatch, "psycopg.invented", False)
        name = "psycopg.interrupting"
        logger = InterruptingLogger(name)
        monkeypatch.setitem(logging.root.manager.loggerDict, name, logger)
        before = read_configuration()
        logger.armed = True

        result = run(self.main)

        assert_failure(result, UNDONE)
        assert logger.armed is False
        after = read_configuration()
        assert {name: after[name] for name in before} == before
        assert change.connections == []
        assert server.connection_count == 0


# ---------- The seed command ----------


@pytest.fixture(autouse=True)
def server(
    test_environment: None, monkeypatch: pytest.MonkeyPatch
) -> Iterator[FakePostgres]:
    """Use a fake server instead of port 5432 in every test of this file."""
    with only_fake_server(monkeypatch) as server:
        yield server


@pytest.fixture(autouse=True)
def protection(server: FakePostgres, monkeypatch: pytest.MonkeyPatch) -> None:
    """Block every other port, also after a test has changed the settings."""
    allow_only_ports(monkeypatch, [server.port])


def replace_adding_rows(
    monkeypatch: pytest.MonkeyPatch, change: Callable[[Connection], None]
) -> None:
    def add(connection: Connection, data: Any) -> dict[str, int]:
        # The command has no option for other data.
        assert data is seed.SAMPLE_DATA
        change(connection)
        return {"users": 2, "categories": 4}

    monkeypatch.setattr(seed, "add_sample_data", add)


class TestSeedCommand(CommandTests):
    def main(self) -> int:
        return seed.main()

    def replace_change(
        self, monkeypatch: pytest.MonkeyPatch, change: Callable[[Connection], None]
    ) -> None:
        replace_adding_rows(monkeypatch, change)

    def test_success_shows_the_added_rows(self, change: Change) -> None:
        result = run(self.main)

        assert result.exit_code == 0
        assert "users: 2" in result.output
        assert "categories: 4" in result.output

    def test_unclear_sample_rows_are_explained(self, change: Change) -> None:
        change.action = raise_error(seed.SampleDataError("An invented explanation."))

        result = run(self.main)

        assert_failure(result, UNDONE)
        assert "An invented explanation." in result.output


def test_only_the_own_port_can_be_reached(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The order is part of the protection. If one step fails, the test stops.

    # Step 1: From here on, no connection can be opened at all.
    recorder = replace_real_connection(monkeypatch)

    # Step 2: The protection must have started automatically.
    protection = find_active_protection()
    change = Change()
    replace_adding_rows(monkeypatch, change)

    # Step 3: The port of the fake server reaches the recorder.
    result = run(seed.main)
    assert result.exit_code == 1
    assert "RecorderReached" in result.output
    assert recorder.call_count == 1
    assert protection.blocked_count == 0

    # Step 4: Only now try other ports. Both must be blocked before the recorder.
    for blocked_count, port in enumerate((STANDARD_PORT, OTHER_PORT), start=1):
        monkeypatch.setenv("POSTGRES_PORT", str(port))
        result = run(seed.main)
        assert result.exit_code == 1
        assert "PortNotAllowedError" in result.output
        assert protection.blocked_count == blocked_count
        assert recorder.call_count == 1

    # Step 5: Nothing was changed or contacted.
    assert change.connections == []
    server = request.getfixturevalue("server")
    assert server.connection_count == 0
