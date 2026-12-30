"""Tests the sample data in subtrack_test. Every test is rolled back.

The expected rows are written by hand from Group 7 of plan.md and do not come from
seed.py. Otherwise, the tests could not find a mistake in it.
"""

from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import Connection, event, text
from sqlalchemy.exc import IntegrityError

from app.seed import SAMPLE_DATA, SampleDataError, add_sample_data
from tests.database.helpers import (
    CHECK_VIOLATION,
    TABLES,
    Row,
    check_tables_are_empty,
    create_user_with_data,
    insert_row,
    notification_values,
    read_all_rows,
    read_row,
    subscription_values,
    update_row,
)

ANA = "seed.ana@example.com"
BEN = "seed.ben@example.com"
PASSWORD_MARKER = "!seed-user-cannot-log-in"

SAMPLE_COUNTS = {
    "users": 2,
    "categories": 4,
    "subscriptions": 6,
    "reminder_rules": 3,
    "subscription_reminder_rules": 5,
    "reminder_notifications": 4,
}
NOTHING_ADDED = dict.fromkeys(SAMPLE_COUNTS, 0)
# The sample data contains no sessions, because sample users cannot log in.
ROWS_AFTER_SEEDING = SAMPLE_COUNTS | {"sessions": 0}

# At every moment, one of the last two has a different date than UTC. After each
# zone, the second call uses the next one.
TIME_ZONES = ("UTC", "Pacific/Kiritimati", "Etc/GMT+12")

# All rows by table, described by what they refer to and not by their id.
Content = dict[str, Counter]


# ---------- Tools ----------


def seed(connection: Connection) -> dict[str, int]:
    return add_sample_data(connection, SAMPLE_DATA)


def set_time_zone(connection: Connection, name: str) -> None:
    connection.execute(text(f"SET LOCAL TIME ZONE '{name}'"))


def notes(key: str) -> str:
    return f"Sample data. Keep this marker: [seed:{key}]"


def find_rows(
    connection: Connection, table: str, condition: str, **values: Any
) -> list[Row]:
    result = connection.execute(
        text(f"SELECT * FROM {table} WHERE {condition}"), values
    )
    return [dict(row) for row in result.mappings()]


def find_user(connection: Connection, email: str = ANA) -> Row:
    [user] = find_rows(connection, "users", "email = :email", email=email)
    return user


def find_category(connection: Connection) -> Row:
    """Return Ana's category Streaming."""
    [category] = find_rows(
        connection,
        "categories",
        "user_id = :user_id AND name = 'Streaming'",
        user_id=find_user(connection)["id"],
    )
    return category


def find_rule(connection: Connection) -> Row:
    """Return Ana's reminder rule for 7 days."""
    [rule] = find_rows(
        connection,
        "reminder_rules",
        "user_id = :user_id AND days_before = 7",
        user_id=find_user(connection)["id"],
    )
    return rule


def find_subscription(connection: Connection, key: str = "ana-video") -> Row:
    [subscription] = find_rows(
        connection, "subscriptions", "notes = :notes", notes=notes(key)
    )
    return subscription


def find_notification(connection: Connection, days_before: int = 1) -> Row:
    """Return a notification of Ana's Example Video."""
    [notification] = find_rows(
        connection,
        "reminder_notifications",
        "subscription_id = :id AND days_before = :days_before",
        id=find_subscription(connection)["id"],
        days_before=days_before,
    )
    return notification


def delete_row(connection: Connection, table: str, row: Row) -> None:
    result = connection.execute(
        text(f"DELETE FROM {table} WHERE id = :id"), {"id": row["id"]}
    )
    assert result.rowcount == 1


def count_rows(connection: Connection) -> dict[str, int]:
    return {
        table: connection.scalar(text(f"SELECT count(*) FROM {table}"))
        for table in TABLES
    }


@contextmanager
def record_commands(connection: Connection) -> Iterator[list[tuple[str, int]]]:
    """Record each command that PostgreSQL completed, and its number of rows."""
    commands: list[tuple[str, int]] = []

    def record(conn: Any, cursor: Any, statement: str, *args: Any) -> None:
        commands.append((statement, cursor.rowcount))

    event.listen(connection, "after_cursor_execute", record)
    try:
        yield commands
    finally:
        event.remove(connection, "after_cursor_execute", record)


def count_inserted_rows(commands: list[tuple[str, int]]) -> dict[str, int]:
    counts: Counter = Counter()
    for statement, row_count in commands:
        words = statement.split()
        if words[0].upper() == "INSERT":
            counts[words[2]] += row_count
    return dict(counts)


def read_content(connection: Connection) -> Content:
    """Read all rows and replace every id by what it refers to."""
    set_time_zone(connection, "UTC")
    rows = {table: find_rows(connection, table, "true") for table in TABLES}
    emails = {row["id"]: row["email"] for row in rows["users"]}
    categories = {row["id"]: row["name"] for row in rows["categories"]}
    subscriptions = {row["id"]: row["notes"] for row in rows["subscriptions"]}
    days = {row["id"]: row["days_before"] for row in rows["reminder_rules"]}
    references = {
        "user_id": emails,
        "category_id": categories,
        "subscription_id": subscriptions,
        "reminder_rule_id": days,
    }
    content = {}
    for table, table_rows in rows.items():
        content[table] = Counter()
        for row in table_rows:
            row.pop("id", None)
            for column, names in references.items():
                if row.get(column) is not None:
                    row[column] = names[row[column]]
            content[table][frozenset(row.items())] += 1
    return content


def expected_content(connection: Connection) -> Content:
    """Return the content that the plan describes for empty tables."""
    now = connection.scalar(text("SELECT now()")).astimezone(UTC)
    today = now.date()

    def in_days(days: int) -> date:
        return today + timedelta(days=days)

    def user(email: str) -> Row:
        return {
            "email": email,
            "password_hash": PASSWORD_MARKER,
            "reminders_enabled": True,
            "created_at": now,
            "updated_at": now,
        }

    def subscription(
        email: str,
        name: str,
        price: str,
        currency: str,
        cycle: str,
        status: str,
        renewal_date: date | None,
        category: str | None,
        key: str,
    ) -> Row:
        return {
            "user_id": email,
            "service_name": name,
            "price": Decimal(price),
            "currency": currency,
            "billing_cycle": cycle,
            "status": status,
            "next_renewal_date": renewal_date,
            "category_id": category,
            "notes": notes(key),
            "created_at": now,
            "updated_at": now,
        }

    def notification(
        key: str,
        days_before: int,
        renewal_date: date,
        status: str,
        sent_at: datetime | None = None,
    ) -> Row:
        return {
            "subscription_id": notes(key),
            "days_before": days_before,
            "renewal_date": renewal_date,
            "status": status,
            "sent_at": sent_at,
            "created_at": now,
        }

    rows = {
        "users": [user(ANA), user(BEN)],
        "categories": [
            {"user_id": email, "name": name, "created_at": now}
            for email, name in (
                (ANA, "Streaming"),
                (ANA, "Productivity"),
                (BEN, "Streaming"),
                (BEN, "Fitness"),
            )
        ],
        "subscriptions": [
            subscription(
                ANA, "Example Video", "9.99", "EUR", "monthly", "active",
                in_days(7), "Streaming", "ana-video",
            ),
            subscription(
                ANA, "Example Music", "59.99", "EUR", "yearly", "active",
                in_days(30), "Streaming", "ana-music",
            ),
            subscription(
                ANA, "Example News", "2.50", "EUR", "weekly", "active",
                in_days(3), None, "ana-news",
            ),
            subscription(
                ANA, "Example Notes", "12.00", "USD", "quarterly", "paused",
                None, "Productivity", "ana-notes",
            ),
            subscription(
                BEN, "Example Video", "19.90", "BAM", "monthly", "active",
                in_days(14), "Streaming", "ben-video",
            ),
            subscription(
                BEN, "Example Gym", "25.00", "BAM", "monthly", "cancelled",
                None, "Fitness", "ben-gym",
            ),
        ],
        "reminder_rules": [
            {"user_id": email, "days_before": days, "created_at": now}
            for email, days in ((ANA, 7), (ANA, 1), (BEN, 3))
        ],
        "subscription_reminder_rules": [
            {"subscription_id": notes(key), "reminder_rule_id": days, "user_id": email}
            for key, days, email in (
                ("ana-video", 7, ANA),
                ("ana-video", 1, ANA),
                ("ana-music", 7, ANA),
                ("ana-news", 1, ANA),
                ("ben-video", 3, BEN),
            )
        ],
        "reminder_notifications": [
            notification(
                "ana-video", 7, in_days(7), "sent",
                datetime.combine(today, time.min, tzinfo=UTC),
            ),
            notification("ana-video", 1, in_days(7), "pending"),
            notification("ana-news", 1, in_days(-4), "failed"),
            notification("ben-video", 3, in_days(14), "pending"),
        ],
        "sessions": [],
    }
    return {
        table: Counter(frozenset(row.items()) for row in table_rows)
        for table, table_rows in rows.items()
    }


def with_invalid_last_notification() -> tuple:
    """Copy the sample data, but let only the last notification be invalid."""
    ana, ben = SAMPLE_DATA
    video, gym = ben.subscriptions
    [notification] = video.notifications
    invalid = replace(notification, days_before=61)
    video = replace(video, notifications=(invalid,))
    return ana, replace(ben, subscriptions=(video, gym))


def check_is_the_expected_rejection(error: IntegrityError) -> None:
    assert error.orig.sqlstate == CHECK_VIOLATION
    constraint = error.orig.diag.constraint_name
    assert constraint == "ck_reminder_notifications_days_before_range"


# ---------- 1. Sample data ----------


def test_empty_tables_receive_exactly_the_sample_data(connection: Connection) -> None:
    added = seed(connection)

    assert added == SAMPLE_COUNTS
    assert count_rows(connection) == ROWS_AFTER_SEEDING
    assert read_content(connection) == expected_content(connection)


# ---------- 2. Repeating ----------


def move_into_the_past(connection: Connection) -> None:
    """Make all rows look as if they had been created 10 days earlier."""
    columns = {
        "users": ("created_at", "updated_at"),
        "categories": ("created_at",),
        "subscriptions": ("created_at", "updated_at", "next_renewal_date"),
        "reminder_rules": ("created_at",),
        "reminder_notifications": ("created_at", "renewal_date", "sent_at"),
    }
    # In UTC, 10 days are always exactly 240 hours, without a change of the clocks.
    set_time_zone(connection, "UTC")
    for table, names in columns.items():
        changes = ", ".join(f"{name} = {name} - interval '10 days'" for name in names)
        connection.execute(text(f"UPDATE {table} SET {changes}"))


@pytest.mark.parametrize("later_day", [False, True])
def test_repeating_adds_and_changes_nothing(
    later_day: bool, connection: Connection
) -> None:
    seed(connection)
    if later_day:
        move_into_the_past(connection)
    subscription = find_subscription(connection)
    update_row(connection, "users", find_user(connection), {"reminders_enabled": False})
    update_row(
        connection, "categories", find_category(connection), {"name": "STREAMING"}
    )
    update_row(
        connection,
        "reminder_notifications",
        find_notification(connection),
        {"status": "failed"},
    )
    update_row(
        connection,
        "subscriptions",
        subscription,
        {"price": "1.23", "notes": f"My text. {notes('ana-video')} More text."},
    )
    create_user_with_data(connection, "own@example.com")
    before = read_all_rows(connection)

    with record_commands(connection) as commands:
        added = seed(connection)

    assert added == NOTHING_ADDED
    assert commands
    kinds = {statement.split()[0].upper() for statement, _ in commands}
    assert kinds == {"SELECT"}
    assert read_all_rows(connection) == before


# ---------- 3. User-created subscription ----------


def test_user_created_subscription_is_not_the_sample(connection: Connection) -> None:
    ana = insert_row(
        connection, "users", {"email": ANA, "password_hash": PASSWORD_MARKER}
    )
    own = insert_row(
        connection,
        "subscriptions",
        subscription_values(ana) | {"service_name": "Example Video"},
    )

    added = seed(connection)

    assert added == SAMPLE_COUNTS | {"users": 1}
    assert read_row(connection, "subscriptions", own) == own
    assert own["id"] < find_subscription(connection)["id"]
    for table in ("subscription_reminder_rules", "reminder_notifications"):
        assert find_rows(connection, table, "subscription_id = :id", id=own["id"]) == []


# ---------- 4. Special cases ----------


def remove_marker(connection: Connection) -> None:
    subscription = find_subscription(connection)
    update_row(connection, "subscriptions", subscription, {"notes": "My own notes"})


def change_email(connection: Connection) -> None:
    update_row(
        connection, "users", find_user(connection), {"email": "changed@example.com"}
    )


def rename_category(connection: Connection) -> None:
    update_row(connection, "categories", find_category(connection), {"name": "Films"})


def delete_category(connection: Connection) -> None:
    delete_row(connection, "categories", find_category(connection))


def change_rule(connection: Connection) -> None:
    update_row(connection, "reminder_rules", find_rule(connection), {"days_before": 14})


def delete_rule(connection: Connection) -> None:
    delete_row(connection, "reminder_rules", find_rule(connection))


def delete_connection(connection: Connection) -> None:
    result = connection.execute(
        text("DELETE FROM subscription_reminder_rules WHERE subscription_id = :id"),
        {"id": find_subscription(connection, "ana-music")["id"]},
    )
    assert result.rowcount == 1


def change_next_renewal(connection: Connection) -> None:
    update_row(
        connection,
        "subscriptions",
        find_subscription(connection),
        {"next_renewal_date": date(2030, 1, 15)},
    )


def empty_next_renewal(connection: Connection) -> None:
    # Only a subscription that is not active may have no renewal date.
    update_row(
        connection,
        "subscriptions",
        find_subscription(connection),
        {"status": "paused", "next_renewal_date": None},
    )


def add_notification_for_another_renewal(connection: Connection) -> None:
    insert_row(
        connection,
        "reminder_notifications",
        notification_values(find_subscription(connection), days_before=1),
    )


def replace_notification_with_own(connection: Connection) -> None:
    sample = find_notification(connection)
    delete_row(connection, "reminder_notifications", sample)
    insert_row(
        connection,
        "reminder_notifications",
        {
            "subscription_id": sample["subscription_id"],
            "renewal_date": sample["renewal_date"],
            "days_before": sample["days_before"],
            "status": "failed",
        },
    )


def change_notification_status(connection: Connection) -> None:
    update_row(
        connection,
        "reminder_notifications",
        find_notification(connection),
        {"status": "failed"},
    )


def delete_notification(connection: Connection) -> None:
    delete_row(connection, "reminder_notifications", find_notification(connection))


def change_notification_renewal(connection: Connection) -> None:
    update_row(
        connection,
        "reminder_notifications",
        find_notification(connection),
        {"renewal_date": date(2030, 1, 15)},
    )


def change_notification_days(connection: Connection) -> None:
    update_row(
        connection,
        "reminder_notifications",
        find_notification(connection),
        {"days_before": 2},
    )


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (
            remove_marker,
            {
                "subscriptions": 1,
                "subscription_reminder_rules": 2,
                "reminder_notifications": 2,
            },
        ),
        (
            change_email,
            {
                "users": 1,
                "categories": 2,
                "subscriptions": 4,
                "reminder_rules": 2,
                "subscription_reminder_rules": 4,
                "reminder_notifications": 3,
            },
        ),
        (rename_category, {"categories": 1}),
        (delete_category, {"categories": 1}),
        (change_rule, {"reminder_rules": 1, "subscription_reminder_rules": 2}),
        (delete_rule, {"reminder_rules": 1, "subscription_reminder_rules": 2}),
        (delete_connection, {"subscription_reminder_rules": 1}),
        (change_next_renewal, {}),
        (empty_next_renewal, {}),
        (add_notification_for_another_renewal, {}),
        (replace_notification_with_own, {}),
        (change_notification_status, {}),
        (delete_notification, {"reminder_notifications": 1}),
        (change_notification_renewal, {"reminder_notifications": 1}),
        (change_notification_days, {"reminder_notifications": 1}),
    ],
)
def test_special_case(
    change: Callable[[Connection], None],
    expected: dict[str, int],
    connection: Connection,
) -> None:
    seed(connection)
    change(connection)
    before = read_all_rows(connection)

    added = seed(connection)

    assert added == NOTHING_ADDED | expected
    after = read_all_rows(connection)
    assert len(after) == len(before) + sum(expected.values())
    # Every row that existed before is unchanged. This includes subscriptions that
    # are not connected to a category that was added again.
    assert {key: after[key] for key in before} == before


@pytest.mark.parametrize(
    "change", [delete_rule, delete_connection, delete_notification]
)
def test_deleted_rows_return_with_their_original_values(
    change: Callable[[Connection], None], connection: Connection
) -> None:
    seed(connection)
    original = read_content(connection)
    change(connection)
    assert read_content(connection) != original

    seed(connection)

    assert read_content(connection) == original


def copy_marker(connection: Connection) -> None:
    update_row(
        connection,
        "subscriptions",
        find_subscription(connection, "ana-music"),
        {"notes": f"{notes('ana-music')} {notes('ana-video')}"},
    )


def replace_password_hash(connection: Connection) -> None:
    update_row(
        connection,
        "users",
        find_user(connection, BEN),
        {"password_hash": "not-a-real-hash"},
    )


@pytest.mark.parametrize("change", [copy_marker, replace_password_hash])
def test_unclear_rows_stop_the_function(
    change: Callable[[Connection], None], connection: Connection
) -> None:
    seed(connection)
    # The missing category is added before the markers are compared.
    delete_category(connection)
    change(connection)
    before = read_all_rows(connection)

    savepoint = connection.begin_nested()
    with pytest.raises(SampleDataError) as raised:
        seed(connection)
    savepoint.rollback()

    assert read_all_rows(connection) == before
    for value in (ANA, BEN, "[seed:", "not-a-real-hash"):
        assert value not in str(raised.value)


def test_notification_is_recognized_by_its_original_renewal(
    connection: Connection,
) -> None:
    seed(connection)
    sample = find_notification(connection)
    own = insert_row(
        connection,
        "reminder_notifications",
        notification_values(find_subscription(connection), days_before=1),
    )
    change_next_renewal(connection)
    before = read_all_rows(connection)

    assert seed(connection) == NOTHING_ADDED
    assert read_all_rows(connection) == before

    delete_row(connection, "reminder_notifications", sample)

    assert seed(connection) == NOTHING_ADDED | {"reminder_notifications": 1}
    assert read_row(connection, "reminder_notifications", own) == own
    [returned] = find_rows(
        connection,
        "reminder_notifications",
        "subscription_id = :subscription_id AND days_before = 1 AND id <> :own_id",
        subscription_id=sample["subscription_id"],
        own_id=own["id"],
    )
    assert returned == sample | {"id": returned["id"]}


# ---------- 5. and 6. Failure and rollback ----------


def test_failure_leaves_existing_rows_unchanged(connection: Connection) -> None:
    create_user_with_data(connection, "own@example.com")
    before = read_all_rows(connection)
    assert {table for table, _ in before} == set(TABLES)

    savepoint = connection.begin_nested()
    with record_commands(connection) as commands:
        with pytest.raises(IntegrityError) as raised:
            add_sample_data(connection, with_invalid_last_notification())
    check_is_the_expected_rejection(raised.value)
    # Without this, the test would not prove that anything was undone.
    inserted = count_inserted_rows(commands)
    assert inserted == SAMPLE_COUNTS | {"reminder_notifications": 3}

    savepoint.rollback()

    assert read_all_rows(connection) == before


def test_failure_in_empty_tables_can_be_undone_completely(
    connection: Connection,
) -> None:
    with pytest.raises(IntegrityError) as raised:
        add_sample_data(connection, with_invalid_last_notification())
    check_is_the_expected_rejection(raised.value)

    connection.rollback()

    # This starts a new transaction.
    check_tables_are_empty(connection)


# ---------- 7. Time zone of the session ----------


def test_today_does_not_depend_on_the_time_zone(connection: Connection) -> None:
    results = []
    for time_zone in TIME_ZONES:
        check_tables_are_empty(connection)
        savepoint = connection.begin_nested()

        set_time_zone(connection, time_zone)
        added = seed(connection)

        content = read_content(connection)
        assert added == SAMPLE_COUNTS
        assert content == expected_content(connection)
        results.append(content)
        savepoint.rollback()
        check_tables_are_empty(connection)

    assert results[0] == results[1] == results[2]


def test_existing_subscription_does_not_depend_on_the_time_zone(
    connection: Connection,
) -> None:
    creation_times = (
        datetime(2026, 3, 1, 0, 30, tzinfo=UTC),
        datetime(2026, 3, 1, 23, 30, tzinfo=UTC),
    )
    next_time_zones = (*TIME_ZONES[1:], TIME_ZONES[0])
    for created_at in creation_times:
        for time_zone, next_time_zone in zip(TIME_ZONES, next_time_zones):
            check_tables_are_empty(connection)
            savepoint = connection.begin_nested()
            check_existing_subscription(
                connection, created_at, time_zone, next_time_zone
            )
            savepoint.rollback()
            check_tables_are_empty(connection)


def check_existing_subscription(
    connection: Connection, created_at: datetime, time_zone: str, next_time_zone: str
) -> None:
    """Let the function recognize a subscription that was created on 2026-03-01."""
    ana = insert_row(
        connection, "users", {"email": ANA, "password_hash": PASSWORD_MARKER}
    )
    category = insert_row(
        connection, "categories", {"user_id": ana["id"], "name": "Streaming"}
    )
    subscription = insert_row(
        connection,
        "subscriptions",
        {
            "user_id": ana["id"],
            "category_id": category["id"],
            "service_name": "Example Video",
            "price": "9.99",
            "currency": "EUR",
            "billing_cycle": "monthly",
            "status": "active",
            "notes": notes("ana-video"),
            "created_at": created_at,
            "updated_at": created_at,
            "next_renewal_date": date(2026, 3, 8),
        },
    )
    existing = read_all_rows(connection)
    assert len(existing) == 3

    set_time_zone(connection, time_zone)
    seed(connection)

    set_time_zone(connection, "UTC")
    after_first_call = read_all_rows(connection)
    assert count_rows(connection) == ROWS_AFTER_SEEDING
    assert {key: after_first_call[key] for key in existing} == existing
    [found] = find_rows(
        connection,
        "subscriptions",
        "user_id = :user_id AND strpos(notes, '[seed:ana-video]') > 0",
        user_id=ana["id"],
    )
    assert found["id"] == subscription["id"]
    notifications = {
        row["days_before"]: (row["renewal_date"], row["status"], row["sent_at"])
        for row in find_rows(
            connection,
            "reminder_notifications",
            "subscription_id = :id",
            id=subscription["id"],
        )
    }
    # Written by hand, and not calculated with the same SQL as in seed.py.
    assert notifications == {
        7: (date(2026, 3, 8), "sent", datetime(2026, 3, 1, 0, 0, tzinfo=UTC)),
        1: (date(2026, 3, 8), "pending", None),
    }

    set_time_zone(connection, next_time_zone)
    assert seed(connection) == NOTHING_ADDED

    set_time_zone(connection, "UTC")
    assert read_all_rows(connection) == after_first_call
