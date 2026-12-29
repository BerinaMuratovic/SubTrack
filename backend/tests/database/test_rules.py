"""Tests the rules that PostgreSQL enforces for stored values (V5).

These tests use plain SQL, so that only PostgreSQL can accept, reject or fill in a
value. Each invalid value is the only difference from otherwise valid data.
"""

from datetime import timedelta
from decimal import Decimal

import pytest
from sqlalchemy import Connection, text

from tests.database.expected_schema import EXPECTED_SCHEMA
from tests.database.helpers import (
    CHECK_VIOLATION,
    GENERATED_ALWAYS,
    NOT_NULL_VIOLATION,
    NUMERIC_OVERFLOW,
    PAST,
    RENEWAL_DATE,
    UNIQUE_VIOLATION,
    Row,
    category_values,
    check_same_description,
    create_user_with_data,
    expect_rejection,
    insert_row,
    new_values,
    read_description,
    read_row,
    rule_values,
    set_lock_timeout,
    update_row,
    user_values,
)

PRICE_CHECK = "ck_subscriptions_price_finite_non_negative"
TABLES_WITH_ID = (
    "users",
    "categories",
    "subscriptions",
    "reminder_rules",
    "reminder_notifications",
    "sessions",
)


@pytest.fixture
def rows(connection: Connection) -> dict[str, Row]:
    """One user with one valid row in each table."""
    return create_user_with_data(connection)


def check_accepted(connection: Connection, table: str, row: Row, changes: Row) -> None:
    """Confirm that PostgreSQL stores exactly the new values."""
    update_row(connection, table, row, changes)
    assert read_row(connection, table, row) == row | changes


def check_rejected(
    connection: Connection, table: str, row: Row, changes: Row, constraint: str
) -> None:
    """Confirm that the named CHECK rule rejects the new values."""
    with expect_rejection(connection, CHECK_VIOLATION, constraint=constraint):
        update_row(connection, table, row, changes)


# --- C1: CHECK rules ---


@pytest.mark.parametrize(
    ("table", "column", "value"),
    [
        *(
            ("subscriptions", "billing_cycle", value)
            for value in ("weekly", "monthly", "quarterly", "yearly")
        ),
        *(
            ("subscriptions", "currency", value)
            for value in ("EUR", "USD", "BAM", "ABC")
        ),
        *(("reminder_rules", "days_before", value) for value in (0, 60)),
        *(("reminder_notifications", "days_before", value) for value in (0, 60)),
        *(
            ("users", "email", value)
            for value in ("ana@example.com", "ana.b+test@mail.example.com")
        ),
        ("sessions", "token_hash", "0123456789abcdef" * 4),
        # The combinations below test every allowed status.
    ],
)
def test_c1_valid_value(
    connection: Connection,
    rows: dict[str, Row],
    table: str,
    column: str,
    value: object,
) -> None:
    check_accepted(connection, table, rows[table], {column: value})


@pytest.mark.parametrize(
    ("table", "column", "value", "constraint"),
    [
        *(
            (
                "subscriptions",
                "billing_cycle",
                value,
                "ck_subscriptions_billing_cycle_allowed",
            )
            for value in ("daily", "Monthly", "")
        ),
        # The saved subscription has a renewal date, so only the status is invalid.
        *(
            ("subscriptions", "status", value, "ck_subscriptions_status_allowed")
            for value in ("expired", "Active", "")
        ),
        # sent_at is NULL, so only the status is invalid.
        *(
            (
                "reminder_notifications",
                "status",
                value,
                "ck_reminder_notifications_status_allowed",
            )
            for value in ("unknown", "Sent", "")
        ),
        *(
            (
                "reminder_rules",
                "days_before",
                value,
                "ck_reminder_rules_days_before_range",
            )
            for value in (-1, 61)
        ),
        *(
            (
                "reminder_notifications",
                "days_before",
                value,
                "ck_reminder_notifications_days_before_range",
            )
            for value in (-1, 61)
        ),
        *(
            ("subscriptions", "currency", value, "ck_subscriptions_currency_format")
            for value in ("eur", "EUr", "EU", "E1R", "E R", "")
        ),
        *(
            ("users", "email", value, "ck_users_email_lowercase")
            for value in ("Ana@example.com", "ana@Example.com")
        ),
        *(
            ("users", "email", value, "ck_users_email_format")
            for value in (
                "",
                "ana.example.com",
                "ana@@example.com",
                "@example.com",
                "ana@example",
                "ana@.com",
                "ana@example.",
                "ana b@example.com",
                "ana@exam ple.com",
            )
        ),
        # Empty, too short, capitals, and a letter that is not hexadecimal.
        *(
            ("sessions", "token_hash", value, "ck_sessions_token_hash_format")
            for value in ("", "a" * 63, "A" * 64, "g" * 64)
        ),
    ],
)
def test_c1_invalid_value(
    connection: Connection,
    rows: dict[str, Row],
    table: str,
    column: str,
    value: object,
    constraint: str,
) -> None:
    check_rejected(connection, table, rows[table], {column: value}, constraint)


@pytest.mark.parametrize("with_date", [True, False], ids=["date", "no-date"])
@pytest.mark.parametrize("status", ["active", "paused", "cancelled"])
def test_c1_subscription_status_and_renewal_date(
    connection: Connection, rows: dict[str, Row], status: str, with_date: bool
) -> None:
    subscription = rows["subscriptions"]
    changes = {
        "status": status,
        "next_renewal_date": RENEWAL_DATE if with_date else None,
    }
    if status == "active" and not with_date:
        check_rejected(
            connection,
            "subscriptions",
            subscription,
            changes,
            "ck_subscriptions_active_has_renewal_date",
        )
    else:
        check_accepted(connection, "subscriptions", subscription, changes)


@pytest.mark.parametrize("with_time", [True, False], ids=["time", "no-time"])
@pytest.mark.parametrize("status", ["pending", "sent", "failed"])
def test_c1_notification_status_and_sending_time(
    connection: Connection, rows: dict[str, Row], status: str, with_time: bool
) -> None:
    notification = rows["reminder_notifications"]
    changes = {"status": status, "sent_at": PAST if with_time else None}
    # Only a sent notification has a sending time, and it must have one.
    if (status == "sent") == with_time:
        check_accepted(connection, "reminder_notifications", notification, changes)
    else:
        check_rejected(
            connection,
            "reminder_notifications",
            notification,
            changes,
            "ck_reminder_notifications_sent_at_matches_status",
        )


@pytest.mark.parametrize("seconds", [-1, 0, 1], ids=["before", "equal", "after"])
def test_c1_session_ends_after_its_creation(
    connection: Connection, rows: dict[str, Row], seconds: int
) -> None:
    session = rows["sessions"]
    changes = {"expires_at": session["created_at"] + timedelta(seconds=seconds)}
    if seconds > 0:
        check_accepted(connection, "sessions", session, changes)
    else:
        check_rejected(
            connection,
            "sessions",
            session,
            changes,
            "ck_sessions_expires_after_creation",
        )


# --- C2: prices ---


def test_c2_zero_is_accepted(connection: Connection, rows: dict[str, Row]) -> None:
    check_accepted(
        connection, "subscriptions", rows["subscriptions"], {"price": Decimal("0")}
    )


@pytest.mark.parametrize("price", ["-0.01", "NaN"])
def test_c2_negative_price_and_nan(
    connection: Connection, rows: dict[str, Row], price: str
) -> None:
    subscription = rows["subscriptions"]
    check_rejected(
        connection, "subscriptions", subscription, {"price": price}, PRICE_CHECK
    )


def test_c2_infinity(connection: Connection, rows: dict[str, Row]) -> None:
    set_lock_timeout(connection)
    subscription = rows["subscriptions"]
    infinity = {"price": "Infinity"}
    original = read_description(connection)
    assert read_price_type(connection) == "numeric(10,2)"

    # Normally, the type of the column rejects infinity before the CHECK rule.
    with expect_rejection(connection, NUMERIC_OVERFLOW):
        update_row(connection, "subscriptions", subscription, infinity)

    outer_savepoint = connection.begin_nested()
    try:
        connection.execute(
            text("ALTER TABLE subscriptions ALTER COLUMN price TYPE NUMERIC")
        )
        assert read_price_type(connection) == "numeric"
        # Now only the CHECK rule can reject it. This uses an inner savepoint.
        check_rejected(connection, "subscriptions", subscription, infinity, PRICE_CHECK)
    finally:
        outer_savepoint.rollback()

    assert read_price_type(connection) == "numeric(10,2)"
    # The constraint and everything else in the schema are as before.
    assert ("subscriptions", "constraint", PRICE_CHECK) in original
    check_same_description(original, read_description(connection))
    assert read_row(connection, "subscriptions", subscription) == subscription


def read_price_type(connection: Connection) -> str:
    return connection.scalar(
        text(
            "SELECT format_type(atttypid, atttypmod) FROM pg_attribute "
            "WHERE attrelid = 'public.subscriptions'::regclass AND attname = 'price'"
        )
    )


# --- C3: required columns ---

REQUIRED_COLUMNS = [
    (table, name, column.default is not None)
    for table, expected in EXPECTED_SCHEMA.items()
    for name, column in expected.columns.items()
    if column.required and name != "id"
]


@pytest.mark.parametrize(
    ("table", "column"), [(table, column) for table, column, _ in REQUIRED_COLUMNS]
)
def test_c3_null_is_rejected(
    connection: Connection, rows: dict[str, Row], table: str, column: str
) -> None:
    with expect_rejection(connection, NOT_NULL_VIOLATION, column=column):
        update_row(connection, table, rows[table], {column: None})


@pytest.mark.parametrize(
    ("table", "column"),
    [
        (table, column)
        for table, column, has_default in REQUIRED_COLUMNS
        if not has_default
    ],
)
def test_c3_missing_value_is_rejected(
    connection: Connection, rows: dict[str, Row], table: str, column: str
) -> None:
    values = new_values(connection, table, rows)
    # The complete row is valid, so only the missing value can cause the rejection.
    savepoint = connection.begin_nested()
    insert_row(connection, table, values)
    savepoint.rollback()
    del values[column]

    with expect_rejection(connection, NOT_NULL_VIOLATION, column=column):
        insert_row(connection, table, values)


# --- C4: blank text ---

# These rules also reject text that contains only whitespace.
NOT_BLANK_RULES = [
    ("users", "password_hash", "ck_users_password_hash_not_blank"),
    ("categories", "name", "ck_categories_name_not_blank"),
    ("subscriptions", "service_name", "ck_subscriptions_service_name_not_blank"),
]


@pytest.mark.parametrize(
    ("table", "column", "constraint"),
    [
        *NOT_BLANK_RULES,
        ("users", "email", "ck_users_email_format"),
        ("subscriptions", "currency", "ck_subscriptions_currency_format"),
        ("subscriptions", "billing_cycle", "ck_subscriptions_billing_cycle_allowed"),
        ("subscriptions", "status", "ck_subscriptions_status_allowed"),
        (
            "reminder_notifications",
            "status",
            "ck_reminder_notifications_status_allowed",
        ),
    ],
)
def test_c4_empty_text_is_rejected(
    connection: Connection,
    rows: dict[str, Row],
    table: str,
    column: str,
    constraint: str,
) -> None:
    check_rejected(connection, table, rows[table], {column: ""}, constraint)


@pytest.mark.parametrize(
    "blank",
    ["   ", "\t\t", "\n\n", " \t\n "],
    ids=["spaces", "tabs", "newlines", "mixture"],
)
@pytest.mark.parametrize(("table", "column", "constraint"), NOT_BLANK_RULES)
def test_c4_whitespace_is_rejected(
    connection: Connection,
    rows: dict[str, Row],
    table: str,
    column: str,
    constraint: str,
    blank: str,
) -> None:
    check_rejected(connection, table, rows[table], {column: blank}, constraint)


@pytest.mark.parametrize(
    ("table", "column"), [(table, column) for table, column, _ in NOT_BLANK_RULES]
)
def test_c4_text_with_a_space_is_accepted(
    connection: Connection, rows: dict[str, Row], table: str, column: str
) -> None:
    check_accepted(connection, table, rows[table], {column: "Video Plus"})


# --- C5: optional columns ---


@pytest.mark.parametrize(
    ("table", "filled", "emptied"),
    [
        # The saved subscription already has a category and a renewal date.
        ("subscriptions", {}, {"category_id": None}),
        ("subscriptions", {}, {"status": "paused", "next_renewal_date": None}),
        ("subscriptions", {"notes": "Shared with family"}, {"notes": None}),
        (
            "reminder_notifications",
            {"status": "sent", "sent_at": PAST},
            {"status": "pending", "sent_at": None},
        ),
    ],
    ids=["category_id", "next_renewal_date", "notes", "sent_at"],
)
def test_c5_optional_column_accepts_null(
    connection: Connection,
    rows: dict[str, Row],
    table: str,
    filled: Row,
    emptied: Row,
) -> None:
    row = rows[table]
    if filled:
        update_row(connection, table, row, filled)
        row = read_row(connection, table, row)
    optional_column = list(emptied)[-1]
    assert row[optional_column] is not None

    check_accepted(connection, table, row, emptied)


# --- C6: default values ---


@pytest.mark.parametrize(
    ("table", "defaults", "times"),
    [
        ("users", {"reminders_enabled": True}, ["created_at", "updated_at"]),
        ("categories", {}, ["created_at"]),
        ("subscriptions", {"status": "active"}, ["created_at", "updated_at"]),
        ("reminder_rules", {}, ["created_at"]),
        ("reminder_notifications", {"status": "pending"}, ["created_at"]),
        ("sessions", {}, ["created_at"]),
    ],
    ids=TABLES_WITH_ID,
)
def test_c6_postgresql_fills_in_defaults(
    connection: Connection,
    rows: dict[str, Row],
    table: str,
    defaults: Row,
    times: list[str],
) -> None:
    values = new_values(connection, table, rows)
    assert not values.keys() & {*defaults, *times}

    row = read_row(connection, table, insert_row(connection, table, values))

    # PostgreSQL's now() returns the same time throughout a transaction.
    now = connection.scalar(text("SELECT now()"))
    expected = defaults | dict.fromkeys(times, now)
    assert {column: row[column] for column in expected} == expected


# --- C7 and C8: unique rules ---


@pytest.mark.parametrize(
    ("table", "unique_columns", "constraint"),
    [
        ("users", ["email"], "uq_users_email"),
        ("categories", ["user_id", "name"], "uq_categories_user_id_lower_name"),
        (
            "reminder_rules",
            ["user_id", "days_before"],
            "uq_reminder_rules_user_id_days_before",
        ),
        (
            "subscription_reminder_rules",
            ["subscription_id", "reminder_rule_id"],
            "pk_subscription_reminder_rules",
        ),
        (
            "reminder_notifications",
            ["subscription_id", "renewal_date", "days_before"],
            "uq_reminder_notifications_subscription_renewal_days",
        ),
        ("sessions", ["token_hash"], "uq_sessions_token_hash"),
    ],
)
def test_c7_duplicate_is_rejected(
    connection: Connection,
    rows: dict[str, Row],
    table: str,
    unique_columns: list[str],
    constraint: str,
) -> None:
    # A valid new row that repeats only the unique combination of the saved row.
    values = new_values(connection, table, rows)
    values |= {column: rows[table][column] for column in unique_columns}

    with expect_rejection(connection, UNIQUE_VIOLATION, constraint=constraint):
        insert_row(connection, table, values)


def test_c8_capitals_do_not_make_a_name_different(
    connection: Connection, rows: dict[str, Row]
) -> None:
    assert rows["categories"]["name"] == "Streaming"
    values = category_values(rows["users"], "streaming")

    with expect_rejection(
        connection, UNIQUE_VIOLATION, constraint="uq_categories_user_id_lower_name"
    ):
        insert_row(connection, "categories", values)


def test_c8_two_users_can_use_the_same_values(
    connection: Connection, rows: dict[str, Row]
) -> None:
    ben = insert_row(connection, "users", user_values("ben@example.com"))
    name = rows["categories"]["name"]
    days_before = rows["reminder_rules"]["days_before"]

    category = insert_row(connection, "categories", category_values(ben, name))
    rule = insert_row(connection, "reminder_rules", rule_values(ben, days_before))

    assert read_row(connection, "categories", category)["name"] == name
    assert read_row(connection, "reminder_rules", rule)["days_before"] == days_before


# --- C9: automatic IDs ---


@pytest.mark.parametrize("table", TABLES_WITH_ID)
def test_c9_postgresql_chooses_the_id(
    connection: Connection, rows: dict[str, Row], table: str
) -> None:
    row = insert_row(connection, table, new_values(connection, table, rows))
    assert isinstance(row["id"], int)
    assert row["id"] != rows[table]["id"]


@pytest.mark.parametrize("supplied_id", [1_000_000, None], ids=["number", "null"])
@pytest.mark.parametrize("table", TABLES_WITH_ID)
def test_c9_supplied_id_is_rejected(
    connection: Connection, rows: dict[str, Row], table: str, supplied_id: int | None
) -> None:
    values = new_values(connection, table, rows) | {"id": supplied_id}

    with expect_rejection(connection, GENERATED_ALWAYS):
        insert_row(connection, table, values)


@pytest.mark.parametrize("table", TABLES_WITH_ID)
def test_c9_changed_id_is_rejected(
    connection: Connection, rows: dict[str, Row], table: str
) -> None:
    row = rows[table]

    with expect_rejection(connection, GENERATED_ALWAYS):
        update_row(connection, table, row, {"id": row["id"] + 1_000_000})

    # Finds the row by its original id and confirms that nothing changed.
    assert read_row(connection, table, row) == row
