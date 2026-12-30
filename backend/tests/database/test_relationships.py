"""Tests relationships, ownership, deletion and updated_at (V4).

Stored values are always read from PostgreSQL again, never only from Python objects
that were already loaded.
"""

from collections.abc import Iterable
from datetime import timedelta
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import Connection, inspect, select, text

from app.models import (
    Base,
    Category,
    ReminderNotification,
    ReminderRule,
    Subscription,
    SubscriptionReminderRule,
    User,
    UserSession,
)
from tests.database.helpers import (
    FOREIGN_KEY_VIOLATION,
    FUTURE,
    PAST,
    RENEWAL_DATE,
    Row,
    by_key,
    category_values,
    connection_values,
    create_user_with_data,
    expect_rejection,
    insert_row,
    notification_values,
    open_session,
    read_all_rows,
    read_row,
    rule_values,
    subscription_values,
    update_row,
    user_values,
)

CATEGORY_KEY = "fk_subscriptions_category"
CONNECTED_SUBSCRIPTION_KEY = "fk_subscription_reminder_rules_subscription"
CONNECTED_RULE_KEY = "fk_subscription_reminder_rules_reminder_rule"


# --- Data and relationships ---


def test_a1_each_kind_of_row_can_be_saved_and_loaded(connection: Connection) -> None:
    saved: list[tuple[type[Base], tuple[Any, ...], Row]] = []

    with open_session(connection) as session:

        def save(model: type[Base], **values: Any) -> tuple[Any, ...]:
            """Save one row and return its primary key."""
            row = model(**values)
            session.add(row)
            session.flush()
            key = inspect(row).identity
            saved.append((model, key, values))
            return key

        (user_id,) = save(
            User,
            email="ana@example.com",
            password_hash="not-a-real-hash",
            reminders_enabled=False,
            created_at=PAST,
            updated_at=PAST,
        )
        (category_id,) = save(
            Category, user_id=user_id, name="Streaming", created_at=PAST
        )
        for price in ("0.00", "9.99", "99999999.99"):
            (subscription_id,) = save(
                Subscription,
                user_id=user_id,
                category_id=category_id,
                service_name="Netflix",
                price=Decimal(price),
                currency="EUR",
                billing_cycle="yearly",
                next_renewal_date=RENEWAL_DATE,
                status="paused",
                notes="Shared with family",
                created_at=PAST,
                updated_at=PAST,
            )
        (rule_id,) = save(
            ReminderRule, user_id=user_id, days_before=7, created_at=PAST
        )
        save(
            SubscriptionReminderRule,
            subscription_id=subscription_id,
            reminder_rule_id=rule_id,
            user_id=user_id,
        )
        save(
            ReminderNotification,
            subscription_id=subscription_id,
            renewal_date=RENEWAL_DATE,
            days_before=7,
            status="sent",
            sent_at=PAST,
            created_at=PAST,
        )
        save(
            UserSession,
            user_id=user_id,
            token_hash="a" * 64,
            created_at=PAST,
            expires_at=FUTURE,
        )
        session.commit()
        # Forget all objects, so that they are really loaded from PostgreSQL.
        session.expunge_all()

        for model, key, values in saved:
            loaded = session.get(model, key)
            assert loaded is not None
            assert {name: getattr(loaded, name) for name in values} == values
            if model is Subscription:
                # A float would not be exact.
                assert isinstance(loaded.price, Decimal)


@pytest.mark.parametrize(
    ("parent", "to_children", "child", "to_parent", "column"),
    [
        (User, "categories", Category, "user", "user_id"),
        (User, "subscriptions", Subscription, "user", "user_id"),
        (User, "reminder_rules", ReminderRule, "user", "user_id"),
        (Category, "subscriptions", Subscription, "category", "category_id"),
        (
            Subscription,
            "reminder_notifications",
            ReminderNotification,
            "subscription",
            "subscription_id",
        ),
    ],
    ids=[
        "user-categories",
        "user-subscriptions",
        "user-reminder_rules",
        "category-subscriptions",
        "subscription-reminder_notifications",
    ],
)
def test_a2_one_to_many_works_from_both_sides(
    connection: Connection,
    parent: type[Base],
    to_children: str,
    child: type[Base],
    to_parent: str,
    column: str,
) -> None:
    # The first user has two rows of each kind, and the second user has one.
    ana = create_user_with_data(connection)
    create_user_with_data(connection, "ben@example.com")
    user, category = ana["users"], ana["categories"]
    insert_row(connection, "categories", category_values(user, "Music"))
    insert_row(connection, "subscriptions", subscription_values(user, category))
    insert_row(connection, "reminder_rules", rule_values(user, 14))
    insert_row(
        connection,
        "reminder_notifications",
        notification_values(ana["subscriptions"], 14),
    )

    rows = read_all_rows(connection)
    parent_ids = [
        row["id"] for (table, _), row in rows.items() if table == parent.__tablename__
    ]
    parent_of = {
        row["id"]: row[column]
        for (table, _), row in rows.items()
        if table == child.__tablename__
    }
    # One parent really has two children and another one has one.
    numbers_of_children = {list(parent_of.values()).count(id_) for id_ in parent_ids}
    assert {1, 2} <= numbers_of_children

    with open_session(connection) as session:
        for parent_id in parent_ids:
            children = getattr(session.get(parent, parent_id), to_children)
            assert sorted(row.id for row in children) == sorted(
                child_id for child_id, id_ in parent_of.items() if id_ == parent_id
            )
        # Forget the loaded objects before testing the other direction.
        session.expunge_all()
        for child_id, parent_id in parent_of.items():
            assert getattr(session.get(child, child_id), to_parent).id == parent_id


def test_a3_many_to_many_works_in_both_directions(connection: Connection) -> None:
    create_user_with_data(connection, "ben@example.com")
    user = insert_row(connection, "users", user_values())
    first, second, unconnected = (
        insert_row(connection, "subscriptions", subscription_values(user))
        for _ in range(3)
    )
    shared_rule, other_rule, unused_rule = (
        insert_row(connection, "reminder_rules", rule_values(user, days))
        for days in (1, 7, 14)
    )
    for subscription, rule in (
        (first, shared_rule),
        (first, other_rule),
        (second, shared_rule),
    ):
        insert_row(
            connection,
            "subscription_reminder_rules",
            connection_values(subscription, rule),
        )

    with open_session(connection) as session:
        for subscription, rules in (
            (first, [shared_rule, other_rule]),
            (second, [shared_rule]),
            (unconnected, []),
        ):
            loaded = session.get(Subscription, subscription["id"])
            assert ids_of(loaded.reminder_rules) == {rule["id"] for rule in rules}
        session.expunge_all()
        for rule, subscriptions in (
            (shared_rule, [first, second]),
            (other_rule, [first]),
            (unused_rule, []),
        ):
            loaded = session.get(ReminderRule, rule["id"])
            assert ids_of(loaded.subscriptions) == {row["id"] for row in subscriptions}


def ids_of(objects: Iterable[Any]) -> set[int]:
    return {row.id for row in objects}


# --- Ownership ---


def test_o1_new_subscription_with_foreign_category(connection: Connection) -> None:
    ana = create_user_with_data(connection)
    ben = create_user_with_data(connection, "ben@example.com")
    values = subscription_values(ana["users"], ben["categories"])

    with expect_rejection(connection, FOREIGN_KEY_VIOLATION, constraint=CATEGORY_KEY):
        insert_row(connection, "subscriptions", values)


def test_o2_existing_subscription_with_foreign_category(
    connection: Connection,
) -> None:
    ana = create_user_with_data(connection)
    ben = create_user_with_data(connection, "ben@example.com")
    changes = {"category_id": ben["categories"]["id"]}

    with expect_rejection(connection, FOREIGN_KEY_VIOLATION, constraint=CATEGORY_KEY):
        update_row(connection, "subscriptions", ana["subscriptions"], changes)


@pytest.mark.parametrize(
    ("owner", "constraint"),
    [
        # The rule does not belong to the owner of the subscription.
        ("subscription", CONNECTED_RULE_KEY),
        # The subscription does not belong to the owner of the rule.
        ("rule", CONNECTED_SUBSCRIPTION_KEY),
    ],
)
def test_o3_connection_to_foreign_rule(
    connection: Connection, owner: str, constraint: str
) -> None:
    ana = create_user_with_data(connection)
    ben = create_user_with_data(connection, "ben@example.com")
    user = ana["users"] if owner == "subscription" else ben["users"]
    values = connection_values(ana["subscriptions"], ben["reminder_rules"])
    values["user_id"] = user["id"]

    with expect_rejection(connection, FOREIGN_KEY_VIOLATION, constraint=constraint):
        insert_row(connection, "subscription_reminder_rules", values)


@pytest.mark.parametrize(
    ("table", "constraint"),
    [("categories", CATEGORY_KEY), ("reminder_rules", CONNECTED_RULE_KEY)],
)
def test_o4_moving_a_used_row_to_another_user(
    connection: Connection, table: str, constraint: str
) -> None:
    ana = create_user_with_data(connection)
    # This user has no other data, so no unique rule can cause the rejection.
    ben = insert_row(connection, "users", user_values("ben@example.com"))

    with expect_rejection(connection, FOREIGN_KEY_VIOLATION, constraint=constraint):
        update_row(connection, table, ana[table], {"user_id": ben["id"]})


def test_o5_moving_a_subscription_with_a_category(connection: Connection) -> None:
    ana = insert_row(connection, "users", user_values())
    ben = insert_row(connection, "users", user_values("ben@example.com"))
    category = insert_row(connection, "categories", category_values(ana))
    subscription = insert_row(
        connection, "subscriptions", subscription_values(ana, category)
    )

    with expect_rejection(connection, FOREIGN_KEY_VIOLATION, constraint=CATEGORY_KEY):
        update_row(connection, "subscriptions", subscription, {"user_id": ben["id"]})


def test_o5_moving_a_subscription_with_a_rule(connection: Connection) -> None:
    ana = insert_row(connection, "users", user_values())
    ben = insert_row(connection, "users", user_values("ben@example.com"))
    subscription = insert_row(connection, "subscriptions", subscription_values(ana))
    rule = insert_row(connection, "reminder_rules", rule_values(ana))
    insert_row(
        connection, "subscription_reminder_rules", connection_values(subscription, rule)
    )

    with expect_rejection(
        connection, FOREIGN_KEY_VIOLATION, constraint=CONNECTED_SUBSCRIPTION_KEY
    ):
        update_row(connection, "subscriptions", subscription, {"user_id": ben["id"]})


@pytest.mark.parametrize("category_owner", ["same user", "another user"])
def test_o6_assigning_a_category_in_python_is_not_saved(
    connection: Connection, category_owner: str
) -> None:
    ana = create_user_with_data(connection)
    ben = create_user_with_data(connection, "ben@example.com")
    if category_owner == "same user":
        category = insert_row(
            connection, "categories", category_values(ana["users"], "Music")
        )
    else:
        category = ben["categories"]
    before = ana["subscriptions"]

    with open_session(connection) as session:
        subscription = session.get(Subscription, before["id"])
        subscription.category = session.get(Category, category["id"])
        # This change is saved, which proves that SQLAlchemy sent an UPDATE.
        subscription.notes = "Edited"
        session.commit()

    after = read_row(connection, "subscriptions", before)
    assert after["notes"] == "Edited"
    assert after["user_id"] == before["user_id"]
    assert after["category_id"] == before["category_id"]


# --- Deletion ---


def check_deletion(
    connection: Connection,
    method: str,
    model: type[Base],
    row: Row,
    *,
    removed: Iterable[tuple[str, Row]],
    kept: Iterable[tuple[str, Row]],
    without_category: Iterable[Row] = (),
) -> None:
    """Delete one row and compare all rows of all tables before and after.

    "removed" and "kept" together must list every row that the test created.
    """
    removed_rows, kept_rows = by_key(removed), by_key(kept)
    # All rows exist before the deletion.
    assert read_all_rows(connection) == removed_rows | kept_rows

    if method == "sql":
        connection.execute(
            text(f"DELETE FROM {model.__tablename__} WHERE id = :id"),
            {"id": row["id"]},
        )
    else:
        with open_session(connection) as session:
            loaded = session.get(model, row["id"])
            # Load all related rows, because SQLAlchemy could try to change them.
            for relationship in inspect(model).relationships:
                getattr(loaded, relationship.key)
            session.delete(loaded)
            session.commit()

    # The only allowed difference is the empty category_id.
    emptied = by_key(
        ("subscriptions", subscription | {"category_id": None})
        for subscription in without_category
    )
    assert emptied.keys() <= kept_rows.keys()
    assert read_all_rows(connection) == kept_rows | emptied


both_methods = pytest.mark.parametrize("method", ["sql", "models"])


@both_methods
def test_d1_deleting_a_category(connection: Connection, method: str) -> None:
    ben = create_user_with_data(connection, "ben@example.com")
    user = insert_row(connection, "users", user_values())
    category = insert_row(connection, "categories", category_values(user))
    other_category = insert_row(
        connection, "categories", category_values(user, "Music")
    )
    first, second = (
        insert_row(connection, "subscriptions", subscription_values(user, category))
        for _ in range(2)
    )
    other = insert_row(
        connection, "subscriptions", subscription_values(user, other_category)
    )

    check_deletion(
        connection,
        method,
        Category,
        category,
        removed=[("categories", category)],
        kept=[
            *ben.items(),
            ("users", user),
            ("categories", other_category),
            ("subscriptions", first),
            ("subscriptions", second),
            ("subscriptions", other),
        ],
        without_category=[first, second],
    )


@both_methods
def test_d2_deleting_a_subscription(connection: Connection, method: str) -> None:
    ben = create_user_with_data(connection, "ben@example.com")
    user = insert_row(connection, "users", user_values())
    category = insert_row(connection, "categories", category_values(user))
    subscription, other = (
        insert_row(connection, "subscriptions", subscription_values(user, category))
        for _ in range(2)
    )
    rules = [
        insert_row(connection, "reminder_rules", rule_values(user, days))
        for days in (7, 14)
    ]
    connections = [
        insert_row(
            connection,
            "subscription_reminder_rules",
            connection_values(subscription, rule),
        )
        for rule in rules
    ]
    other_connection = insert_row(
        connection, "subscription_reminder_rules", connection_values(other, rules[0])
    )
    notifications = [
        insert_row(
            connection,
            "reminder_notifications",
            notification_values(subscription, days),
        )
        for days in (7, 14)
    ]
    other_notification = insert_row(
        connection, "reminder_notifications", notification_values(other)
    )

    check_deletion(
        connection,
        method,
        Subscription,
        subscription,
        removed=[
            ("subscriptions", subscription),
            *(("subscription_reminder_rules", row) for row in connections),
            *(("reminder_notifications", row) for row in notifications),
        ],
        kept=[
            *ben.items(),
            ("users", user),
            ("categories", category),
            ("subscriptions", other),
            *(("reminder_rules", row) for row in rules),
            ("subscription_reminder_rules", other_connection),
            ("reminder_notifications", other_notification),
        ],
    )


@both_methods
def test_d3_deleting_a_reminder_rule(connection: Connection, method: str) -> None:
    ben = create_user_with_data(connection, "ben@example.com")
    user = insert_row(connection, "users", user_values())
    subscriptions = [
        insert_row(connection, "subscriptions", subscription_values(user))
        for _ in range(2)
    ]
    notifications = [
        insert_row(connection, "reminder_notifications", notification_values(row))
        for row in subscriptions
    ]
    rule = insert_row(connection, "reminder_rules", rule_values(user, 7))
    other_rule = insert_row(connection, "reminder_rules", rule_values(user, 14))
    connections = [
        insert_row(
            connection, "subscription_reminder_rules", connection_values(row, rule)
        )
        for row in subscriptions
    ]
    other_connection = insert_row(
        connection,
        "subscription_reminder_rules",
        connection_values(subscriptions[0], other_rule),
    )

    check_deletion(
        connection,
        method,
        ReminderRule,
        rule,
        removed=[
            ("reminder_rules", rule),
            *(("subscription_reminder_rules", row) for row in connections),
        ],
        kept=[
            *ben.items(),
            ("users", user),
            *(("subscriptions", row) for row in subscriptions),
            *(("reminder_notifications", row) for row in notifications),
            ("reminder_rules", other_rule),
            ("subscription_reminder_rules", other_connection),
        ],
    )


@both_methods
def test_d4_deleting_a_user(connection: Connection, method: str) -> None:
    ana = create_user_with_data(connection)
    ben = create_user_with_data(connection, "ben@example.com")

    check_deletion(
        connection,
        method,
        User,
        ana["users"],
        removed=ana.items(),
        kept=ben.items(),
    )


# --- Time of the last change ---


@pytest.mark.parametrize(
    ("model", "column", "new_value"),
    [(User, "reminders_enabled", False), (Subscription, "notes", "Edited")],
    ids=["users", "subscriptions"],
)
def test_t1_editing_sets_only_updated_at(
    connection: Connection, model: type[Base], column: str, new_value: object
) -> None:
    # now() stays the same during a transaction, so both times must be in the past.
    past_times = {"created_at": PAST, "updated_at": PAST + timedelta(days=1)}
    row = insert_row(connection, "users", user_values() | past_times)
    if model is Subscription:
        row = insert_row(
            connection, "subscriptions", subscription_values(row) | past_times
        )

    with open_session(connection) as session:
        loaded = session.scalars(select(model).where(model.id == row["id"])).one()
        setattr(loaded, column, new_value)
        session.commit()

    after = read_row(connection, model.__tablename__, row)
    assert after[column] == new_value
    assert after["updated_at"] > past_times["updated_at"]
    assert after["created_at"] == past_times["created_at"]
