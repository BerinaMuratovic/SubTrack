"""Shared tools of the database tests: sample rows, expected errors and descriptions.

No function here opens a connection. Each one uses the checked connection of the test.
Table and column names in the SQL come only from the test code, never from input.
"""

from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime
from hashlib import sha256
from typing import Any

import pytest
from sqlalchemy import Connection, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from tests.database.expected_schema import EXPECTED_SCHEMA

TABLES = tuple(EXPECTED_SCHEMA)
RENEWAL_DATE = date(2030, 1, 15)
PAST = datetime(2020, 1, 1, 12, 0, tzinfo=UTC)
FUTURE = datetime(2100, 1, 1, 12, 0, tzinfo=UTC)

# PostgreSQL's codes for the types of errors.
NOT_NULL_VIOLATION = "23502"
FOREIGN_KEY_VIOLATION = "23503"
UNIQUE_VIOLATION = "23505"
CHECK_VIOLATION = "23514"
NUMERIC_OVERFLOW = "22003"
GENERATED_ALWAYS = "428C9"

# One row, as column names and values.
Row = dict[str, Any]
# The table and the primary key of a row.
RowKey = tuple[str, tuple[int, ...]]
# The table, the kind ("column", "constraint" or "index") and the name of a part.
PartKey = tuple[str, str, str]
Description = dict[PartKey, tuple[Any, ...]]


# --- Empty tables ---


def find_filled_tables(connection: Connection) -> list[str]:
    """Return the names of all tables that contain at least one row."""
    return [
        table
        for table in TABLES
        if connection.scalar(text(f"SELECT count(*) FROM {table}")) != 0
    ]


def check_tables_are_empty(connection: Connection) -> None:
    """Stop if an earlier test left a row behind."""
    filled_tables = find_filled_tables(connection)
    if filled_tables:
        pytest.fail(
            f"These tables are not empty: {', '.join(filled_tables)}", pytrace=False
        )


# --- Transactions and expected errors ---


def open_session(connection: Connection) -> Session:
    """Open a session whose commit ends only a savepoint, not the transaction."""
    return Session(bind=connection, join_transaction_mode="create_savepoint")


def set_lock_timeout(connection: Connection) -> None:
    """Let a blocked command fail instead of waiting forever."""
    connection.execute(text("SET LOCAL lock_timeout = '5s'"))


@contextmanager
def expect_rejection(
    connection: Connection,
    code: str,
    *,
    constraint: str | None = None,
    column: str | None = None,
) -> Iterator[None]:
    """Confirm that PostgreSQL rejects the commands in this block for one reason.

    The block runs inside a savepoint, so the test can continue afterwards.
    """
    savepoint = connection.begin_nested()
    try:
        with pytest.raises(DBAPIError) as raised:
            yield
    finally:
        savepoint.rollback()
    error = raised.value.orig
    actual = (error.sqlstate, error.diag.constraint_name, error.diag.column_name)
    expected = (code, constraint, column)
    assert actual == expected, f"Rejected because of {actual}, expected {expected}"
    # The transaction must still be usable.
    assert connection.scalar(text("SELECT 1")) == 1


# --- Writing and reading rows with plain SQL ---


def insert_row(connection: Connection, table: str, values: Row) -> Row:
    """Insert one row and return it with everything that PostgreSQL filled in."""
    columns = ", ".join(values)
    placeholders = ", ".join(f":{column}" for column in values)
    result = connection.execute(
        text(f"INSERT INTO {table} ({columns}) VALUES ({placeholders}) RETURNING *"),
        values,
    )
    return dict(result.mappings().one())


def update_row(connection: Connection, table: str, row: Row, changes: Row) -> None:
    """Change only the given columns of one existing row."""
    assignments = ", ".join(f"{column} = :new_{column}" for column in changes)
    condition, parameters = _find_by_key(table, row)
    parameters |= {f"new_{column}": value for column, value in changes.items()}
    result = connection.execute(
        text(f"UPDATE {table} SET {assignments} WHERE {condition}"), parameters
    )
    assert result.rowcount == 1, f"Changed {result.rowcount} rows instead of one"


def read_row(connection: Connection, table: str, row: Row) -> Row:
    """Read one row from PostgreSQL again."""
    condition, parameters = _find_by_key(table, row)
    result = connection.execute(
        text(f"SELECT * FROM {table} WHERE {condition}"), parameters
    )
    return dict(result.mappings().one())


def read_all_rows(
    connection: Connection, tables: Iterable[str] = TABLES
) -> dict[RowKey, Row]:
    """Read every row of all tables, or of the given ones, from PostgreSQL."""
    return by_key(
        (table, dict(row))
        for table in tables
        for row in connection.execute(text(f"SELECT * FROM {table}")).mappings()
    )


def by_key(rows: Iterable[tuple[str, Row]]) -> dict[RowKey, Row]:
    """Arrange rows by table and primary key, so that they can be compared."""
    return {
        (table, tuple(row[column] for column in key_columns(table))): row
        for table, row in rows
    }


def key_columns(table: str) -> tuple[str, ...]:
    if table == "subscription_reminder_rules":
        return ("subscription_id", "reminder_rule_id")
    return ("id",)


def _find_by_key(table: str, row: Row) -> tuple[str, Row]:
    columns = key_columns(table)
    condition = " AND ".join(f"{column} = :key_{column}" for column in columns)
    return condition, {f"key_{column}": row[column] for column in columns}


# --- Valid sample data ---
#
# These functions leave out optional columns and columns with a default value. Only
# next_renewal_date is included, because an active subscription needs it.


def user_values(email: str = "ana@example.com") -> Row:
    return {"email": email, "password_hash": "not-a-real-hash"}


def category_values(user: Row, name: str = "Streaming") -> Row:
    return {"user_id": user["id"], "name": name}


def subscription_values(user: Row, category: Row | None = None) -> Row:
    values = {
        "user_id": user["id"],
        "service_name": "Netflix",
        "price": "9.99",
        "currency": "EUR",
        "billing_cycle": "monthly",
        "next_renewal_date": RENEWAL_DATE,
    }
    if category is not None:
        values["category_id"] = category["id"]
    return values


def rule_values(user: Row, days_before: int = 7) -> Row:
    return {"user_id": user["id"], "days_before": days_before}


def connection_values(subscription: Row, rule: Row) -> Row:
    """Connect a subscription with a reminder rule of the same user."""
    return {
        "subscription_id": subscription["id"],
        "reminder_rule_id": rule["id"],
        "user_id": subscription["user_id"],
    }


def notification_values(subscription: Row, days_before: int = 7) -> Row:
    return {
        "subscription_id": subscription["id"],
        "renewal_date": RENEWAL_DATE,
        "days_before": days_before,
    }


def session_values(user: Row, token: str = "first-token") -> Row:
    """Return a login session. The email makes the hash different for each user."""
    return {
        "user_id": user["id"],
        "token_hash": sha256(f"{user['email']} {token}".encode()).hexdigest(),
        "expires_at": FUTURE,
    }


def create_user_with_data(
    connection: Connection, email: str = "ana@example.com"
) -> dict[str, Row]:
    """Save a user with one connected row in each of the other six tables."""
    user = insert_row(connection, "users", user_values(email))
    category = insert_row(connection, "categories", category_values(user))
    subscription = insert_row(
        connection, "subscriptions", subscription_values(user, category)
    )
    rule = insert_row(connection, "reminder_rules", rule_values(user))
    return {
        "users": user,
        "categories": category,
        "subscriptions": subscription,
        "reminder_rules": rule,
        "subscription_reminder_rules": insert_row(
            connection,
            "subscription_reminder_rules",
            connection_values(subscription, rule),
        ),
        "reminder_notifications": insert_row(
            connection, "reminder_notifications", notification_values(subscription)
        ),
        "sessions": insert_row(connection, "sessions", session_values(user)),
    }


def new_values(connection: Connection, table: str, rows: dict[str, Row]) -> Row:
    """Return valid values for one more row next to those of create_user_with_data."""
    user = rows["users"]
    subscription = rows["subscriptions"]
    if table == "users":
        return user_values("new@example.com")
    if table == "categories":
        return category_values(user, "Music")
    if table == "subscriptions":
        return subscription_values(user)
    if table == "reminder_rules":
        return rule_values(user, days_before=14)
    if table == "subscription_reminder_rules":
        # A subscription and a rule can be connected only once.
        rule = insert_row(connection, "reminder_rules", rule_values(user, 30))
        return connection_values(subscription, rule)
    if table == "reminder_notifications":
        return notification_values(subscription, days_before=14)
    if table == "sessions":
        return session_values(user, "second-token")
    raise ValueError(f"Unknown table: {table}")


# --- PostgreSQL's own description of the schema ---


def read_existing_tables(connection: Connection) -> set[str]:
    """Return which of the application's tables exist."""
    names = connection.scalars(
        text("SELECT tablename::text FROM pg_tables WHERE schemaname = 'public'")
    )
    return set(names) & set(TABLES)


def read_description(connection: Connection) -> Description:
    """Read how PostgreSQL describes the tables in TABLES. Other tables are ignored.

    Values: (type, required, default, identity) for a column, (kind, definition) for
    a constraint and (definition,) for an index.
    """
    columns = connection.execute(
        text(
            "SELECT c.relname::text, 'column', a.attname::text, "
            "format_type(a.atttypid, a.atttypmod), a.attnotnull, "
            "pg_get_expr(d.adbin, d.adrelid), a.attidentity::text "
            "FROM pg_attribute a "
            "JOIN pg_class c ON c.oid = a.attrelid "
            "LEFT JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum "
            "WHERE c.relnamespace = 'public'::regnamespace AND c.relkind = 'r' "
            "AND a.attnum > 0 AND NOT a.attisdropped"
        )
    ).all()
    constraints = connection.execute(
        text(
            "SELECT c.relname::text, 'constraint', k.conname::text, "
            "k.contype::text, pg_get_constraintdef(k.oid) "
            "FROM pg_constraint k "
            "JOIN pg_class c ON c.oid = k.conrelid "
            "WHERE c.relnamespace = 'public'::regnamespace"
        )
    ).all()
    indexes = connection.execute(
        text(
            "SELECT c.relname::text, 'index', n.relname::text, "
            "pg_get_indexdef(i.indexrelid) "
            "FROM pg_index i "
            "JOIN pg_class c ON c.oid = i.indrelid "
            "JOIN pg_class n ON n.oid = i.indexrelid "
            "WHERE c.relnamespace = 'public'::regnamespace"
        )
    ).all()
    return {
        (table, kind, name): tuple(values)
        for table, kind, name, *values in [*columns, *constraints, *indexes]
        if table in TABLES
    }


def find_differences(
    first: Description, second: Description
) -> dict[PartKey, tuple[Any, Any]]:
    """Return every part that is missing or different in one of the descriptions."""
    return {
        key: (first.get(key), second.get(key))
        for key in sorted(first.keys() | second.keys())
        if first.get(key) != second.get(key)
    }


def check_same_description(expected: Description, actual: Description) -> None:
    """Fail with a complete list of differences. pytest would shorten a long one."""
    differences = find_differences(expected, actual)
    if differences:
        lines = [
            f"{' '.join(key)}: expected {first}, found {second}"
            for key, (first, second) in differences.items()
        ]
        pytest.fail("The schemas differ:\n" + "\n".join(lines), pytrace=False)
