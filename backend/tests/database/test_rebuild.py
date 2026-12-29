"""Proves with PostgreSQL that a failed rebuild of subtrack_test is undone.

Do not run this test before the review described in Group 5 of plan.md.
"""

import pytest
from psycopg.pq import TransactionStatus
from sqlalchemy import Connection, text

from app.config import Settings
from tests.safe_test_database import (
    TEST_DATABASE,
    open_connection,
    rebuild,
    upgrade_to_head,
)

TABLES = (
    "users",
    "categories",
    "subscriptions",
    "reminder_rules",
    "subscription_reminder_rules",
    "reminder_notifications",
    "sessions",
)


class DeliberateError(Exception):
    """Raised on purpose, so that the rebuild fails before its commit."""


def read_objects(connection: Connection) -> dict[tuple[str, str], int]:
    """Return the OIDs of all tables (r), indexes (i) and sequences (S)."""
    rows = connection.execute(
        text(
            "SELECT relkind::text, relname::text, oid::bigint FROM pg_class "
            "WHERE relnamespace = 'public'::regnamespace "
            "AND relkind IN ('r', 'i', 'S')"
        )
    )
    return {(kind, name): oid for kind, name, oid in rows}


def read_versions(connection: Connection) -> list[str]:
    """Return the content of Alembic's own table."""
    return list(connection.scalars(text("SELECT version_num FROM alembic_version")))


def read_transaction_id(connection: Connection) -> str:
    return connection.scalar(text("SELECT pg_current_xact_id()::text"))


def test_failed_rebuild_restores_the_database(database_settings: Settings) -> None:
    with open_connection(database_settings, TEST_DATABASE) as connection:
        objects_before = read_objects(connection)
        versions_before = read_versions(connection)
    assert {("r", table) for table in TABLES} <= objects_before.keys()

    transaction_ids = []
    error = DeliberateError()

    def upgrade_and_fail(connection: Connection) -> None:
        transaction_ids.append(read_transaction_id(connection))
        upgrade_to_head(connection)
        # The same number proves that the migration did not end the transaction.
        assert read_transaction_id(connection) == transaction_ids[0]
        # New OIDs prove that the tables were really built again.
        rebuilt = read_objects(connection)
        for table in TABLES:
            assert rebuilt["r", table] != objects_before["r", table]
        raise error

    with open_connection(database_settings, TEST_DATABASE) as connection:
        # A blocked command fails instead of waiting forever.
        connection.execute(text("SET LOCAL lock_timeout = '5s'"))
        with pytest.raises(DeliberateError) as raised:
            rebuild(connection, upgrade_and_fail)
        assert raised.value is error
        # Checked while the connection is open, so closing it is not the reason.
        driver_connection = connection.connection.driver_connection
        assert driver_connection.info.transaction_status == TransactionStatus.IDLE

    with open_connection(database_settings, TEST_DATABASE) as connection:
        status = connection.scalar(
            text("SELECT pg_xact_status(CAST(:id AS xid8))"),
            {"id": transaction_ids[0]},
        )
        assert status == "aborted"
        assert read_objects(connection) == objects_before
        assert read_versions(connection) == versions_before
