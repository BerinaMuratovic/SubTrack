"""Configures the connection to PostgreSQL."""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from time import monotonic
from typing import Any

import psycopg
from sqlalchemy import URL, Engine, create_engine, event
from sqlalchemy.orm import Session

from app.config import Settings

# Psycopg does not support a shorter connection timeout than 2 seconds.
CONNECT_TIMEOUT_SECONDS = 2
# Applies to every use of the engine, not only to the health check.
# Slow work such as password hashing must not hold a connection.
POOL_TIMEOUT_SECONDS = 0.5
# The longest wait for one answer. Used only inside time_limit.
RESPONSE_TIMEOUT_SECONDS = 1
# The longest time for one use of database_session.
SESSION_TIMEOUT_SECONDS = 4

# The time at which the current operation must end, or None without a limit.
# Each request has its own value, so requests cannot affect each other.
_deadline: ContextVar[float | None] = ContextVar("deadline", default=None)


@contextmanager
def time_limit(seconds: float) -> Iterator[None]:
    """Limit the total time that the database work inside this block may take."""
    token = _deadline.set(monotonic() + seconds)
    try:
        yield
    finally:
        _deadline.reset(token)


class LimitedConnection(psycopg.Connection):
    """A connection that stops waiting for the database inside time_limit."""

    def wait(self, gen: Any, *args: Any, **kwargs: Any) -> Any:
        """Wait for an answer. Psycopg calls this for every database operation."""
        deadline = _deadline.get()
        if deadline is not None:
            remaining = max(0.0, deadline - monotonic())
            kwargs["timeout"] = min(RESPONSE_TIMEOUT_SECONDS, remaining)
        try:
            return super().wait(gen, *args, **kwargs)
        except psycopg.OperationalError as error:
            # Errors sent by PostgreSQL have a code. Without one, the answer did not
            # arrive or the connection was lost. Closing the connection makes
            # SQLAlchemy discard it instead of using it again.
            if error.sqlstate is None:
                self.close()
            raise


def _connect(_dialect: Any, _record: Any, args: Any, kwargs: Any) -> LimitedConnection:
    """Open a connection, unless the time limit could pass while connecting."""
    deadline = _deadline.get()
    if deadline is not None and deadline - monotonic() < CONNECT_TIMEOUT_SECONDS:
        raise psycopg.OperationalError("Not enough time left to connect")
    return LimitedConnection.connect(*args, **kwargs)


def create_database_engine(settings: Settings) -> Engine:
    """Create the engine that manages database connections.

    This does not connect yet. The first connection is opened when it is needed,
    so the backend can start while the database is unavailable.
    """
    # URL.create handles special characters and hides the password when printed.
    url = URL.create(
        drivername="postgresql+psycopg",
        username=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
        host=settings.postgres_host,
        port=settings.postgres_port,
        database=settings.postgres_db,
    )
    engine = create_engine(
        url,
        # Replace connections that broke, for example after a database restart.
        pool_pre_ping=True,
        pool_timeout=POOL_TIMEOUT_SECONDS,
        # Keep the values of a failed query out of error messages.
        hide_parameters=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )
    # Make the engine use LimitedConnection.
    event.listen(engine, "do_connect", _connect)
    return engine


@contextmanager
def database_session(engine: Engine) -> Iterator[Session]:
    """Save all changes in this block together, or none of them."""
    with time_limit(SESSION_TIMEOUT_SECONDS), Session(engine) as session, session.begin():
        yield session
