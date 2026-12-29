"""Opens checked connections for the database tests and prepares subtrack_test.

Every connection of the database tests must come from open_connection or
open_test_engine. The names of the two allowed databases are fixed here and never
come from the settings.
"""

import os
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Connection, Engine, event, text
from sqlalchemy.exc import DBAPIError

from app.config import Settings
from app.connection_checks import ConnectionCheckError, check_connection
from app.database import create_database_engine

# PostgreSQL provides this database. It is used only to create the test database.
ADMINISTRATIVE_DATABASE = "postgres"
TEST_DATABASE = "subtrack_test"
ALLOWED_HOSTS = ("127.0.0.1", "localhost")

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


# In this file, pytest.fail is never called inside an except block. The original
# error can contain connection details and would otherwise stay attached.


def load_settings() -> Settings:
    """Read the settings, or stop without showing any of their values."""
    settings = None
    try:
        settings = Settings()
    except ValueError:  # Includes the errors of Pydantic.
        pass
    if settings is None:
        pytest.fail(
            "The backend settings are missing or invalid. "
            "Compare .env with .env.example.",
            pytrace=False,
        )
    return settings


def check_settings(settings: Settings) -> None:
    """Stop if the settings or PGHOSTADDR do not allow safe database tests."""
    if settings.postgres_db in (ADMINISTRATIVE_DATABASE, TEST_DATABASE):
        pytest.fail(
            "POSTGRES_DB is a name that is reserved for the database tests. "
            "The development database needs a different name.",
            pytrace=False,
        )
    if settings.postgres_host not in ALLOWED_HOSTS:
        pytest.fail("POSTGRES_HOST is not an approved local host.", pytrace=False)
    # Psycopg would connect to this address instead of the configured host. After
    # connecting, it is too late: the other server has already received credentials.
    if "PGHOSTADDR" in os.environ:
        pytest.fail(
            "The environment variable PGHOSTADDR is set and could redirect the "
            "connection. Remove it before running the database tests.",
            pytrace=False,
        )


@contextmanager
def open_connection(settings: Settings, database: str) -> Iterator[Connection]:
    """Open one connection and provide it only after all checks have passed."""
    if database not in (ADMINISTRATIVE_DATABASE, TEST_DATABASE):
        pytest.fail(
            "Database tests may only open their own two databases.", pytrace=False
        )
    check_settings(settings)
    # The new name replaces the name of the development database. The fixed address
    # avoids looking up localhost, which could lead to another computer.
    engine = create_database_engine(
        settings.model_copy(
            update={"postgres_db": database, "postgres_host": "127.0.0.1"}
        )
    )
    try:
        connection = _connect(engine)
        try:
            _verify(connection, database)
            yield connection
        finally:
            connection.close()
    finally:
        # Close the connection completely instead of keeping it in the pool.
        engine.dispose()


@contextmanager
def open_test_engine(settings: Settings) -> Iterator[Engine]:
    """Provide an engine for subtrack_test that checks each connection before use.

    Only for code that opens and saves its own transactions.
    """
    check_settings(settings)
    engine = create_database_engine(
        settings.model_copy(
            update={"postgres_db": TEST_DATABASE, "postgres_host": "127.0.0.1"}
        )
    )
    event.listen(engine, "engine_connect", _verify_before_use)
    try:
        yield engine
    finally:
        engine.dispose()


def _verify_before_use(connection: Connection) -> None:
    _verify(connection, TEST_DATABASE)
    # The checks only read. End their transaction, so that the test starts its own.
    connection.rollback()


def _connect(engine: Engine) -> Connection:
    connection = None
    try:
        connection = engine.connect()
    except (DBAPIError, psycopg.Error):
        pass
    if connection is None:
        pytest.fail(
            "Could not connect to PostgreSQL. Check that the database is running "
            "and that POSTGRES_USER, POSTGRES_PASSWORD and POSTGRES_PORT are correct.",
            pytrace=False,
        )
    return connection


def _verify(connection: Connection, database: str) -> None:
    problem = None
    try:
        check_connection(connection, database)
    except ConnectionCheckError as error:
        problem = str(error)
    if problem is not None:
        pytest.fail(problem, pytrace=False)


def create_test_database(settings: Settings) -> None:
    """Create subtrack_test if it is missing."""
    with open_connection(settings, ADMINISTRATIVE_DATABASE) as connection:
        # The checks started a transaction, but only read. End it, because the mode
        # cannot be changed inside a transaction.
        connection.rollback()
        # PostgreSQL does not allow CREATE DATABASE inside a transaction.
        connection.execution_options(isolation_level="AUTOCOMMIT")
        count = connection.scalar(
            text(
                "SELECT count(*)::text FROM pg_database WHERE datname = 'subtrack_test'"
            )
        )
        if count == "0":
            connection.execute(text("CREATE DATABASE subtrack_test"))


def alembic_config(connection: Connection) -> Config:
    """Make Alembic use this open connection instead of the settings."""
    return Config(ALEMBIC_INI, attributes={"connection": connection})


def upgrade_to_head(connection: Connection) -> None:
    """Apply all migrations inside the open transaction of the connection."""
    command.upgrade(alembic_config(connection), "head")


def rebuild(
    connection: Connection,
    last_step: Callable[[Connection], None] = upgrade_to_head,
) -> None:
    """Empty the test database and build the schema again, completely or not at all.

    A test can replace the last step to cause an error before the commit.
    """
    try:
        # Check again directly before deleting, in case of a wrong connection.
        _verify(connection, TEST_DATABASE)
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
        last_step(connection)
        # Alembic does not commit a transaction that it did not start.
        connection.commit()
    except BaseException:
        connection.rollback()
        raise


def rebuild_test_database(settings: Settings) -> None:
    """Rebuild subtrack_test through a new checked connection."""
    with open_connection(settings, TEST_DATABASE) as connection:
        rebuild(connection)
