"""Tests the subscription endpoints together with subtrack_test (V3, V5 and V7).

"app" must come before "connection" in each test, so that "connection" is closed before
the rows are deleted. "Today" is always the same date.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal
from threading import Barrier
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Connection, Engine, event

from app.dependencies import get_today
from app.services.subscriptions import RenewalDateMissingError, change_subscription
from tests.database.browsers import open_browser
from tests.database.helpers import (
    connection_values,
    insert_row,
    notification_values,
    read_all_rows,
    rule_values,
)

ANA = "ana@example.com"
BEN = "ben@example.com"
TODAY = date(2027, 3, 10)
NETFLIX = {
    "service_name": "Netflix",
    "price": "12.99",
    "currency": "EUR",
    "billing_cycle": "monthly",
    "renewal_date": "2027-01-31",
}
MISSING_DATE = {"detail": "An active subscription needs a renewal date."}


@pytest.fixture
def ana(app: FastAPI) -> TestClient:
    """Fix the date, and open a browser in which Ana is logged in."""
    app.dependency_overrides[get_today] = lambda: TODAY
    return open_browser(app, ANA)


def create(browser: TestClient, **fields: Any) -> dict[str, Any]:
    response = browser.post("/subscriptions", json=NETFLIX | fields)
    assert response.status_code == 201
    return response.json()


def change(browser: TestClient, subscription: dict[str, Any], **fields: Any) -> Any:
    return browser.patch(f"/subscriptions/{subscription['id']}", json=fields)


def create_category(browser: TestClient, name: str = "Streaming") -> int:
    return browser.post("/categories", json={"name": name}).json()["id"]


def read_subscriptions(connection: Connection) -> list[dict[str, Any]]:
    return list(read_all_rows(connection, ["subscriptions"]).values())


# ---------- Complete process ----------


def test_create_read_change_and_delete(ana: TestClient, connection: Connection) -> None:
    category_id = create_category(ana)

    created = create(ana, category_id=category_id, notes="Family plan", price="5")

    assert created == NETFLIX | {
        "id": created["id"],
        "category_id": category_id,
        "price": "5.00",
        "monthly_cost": "5.00",
        "yearly_cost": "60.00",
        "next_renewal_date": "2027-03-31",
        "status": "active",
        "notes": "Family plan",
        "created_at": created["created_at"],
        "updated_at": created["created_at"],
    }
    address = f"/subscriptions/{created['id']}"
    assert ana.get(address).json() == created

    changed = change(ana, created, price="6.50").json()

    # Only the price, its costs and the time of the change are different.
    assert changed["updated_at"] > created["updated_at"]
    assert changed == created | {
        "price": "6.50",
        "monthly_cost": "6.50",
        "yearly_cost": "78.00",
        "updated_at": changed["updated_at"],
    }
    assert ana.get(address).json() == changed
    assert ana.get("/subscriptions").json() == [changed]
    [row] = read_subscriptions(connection)
    assert row["price"] == Decimal("6.50")

    assert ana.delete(address).status_code == 204
    assert ana.get(address).status_code == 404
    assert ana.get("/subscriptions").json() == []


def test_every_field_can_be_changed(ana: TestClient) -> None:
    created = create(ana)
    new_values = {
        "service_name": "Spotify",
        "category_id": create_category(ana),
        "price": "20.00",
        "currency": "BAM",
        "billing_cycle": "quarterly",
        "renewal_date": "2026-11-30",
        "status": "paused",
        "notes": "New",
    }

    changed = change(ana, created, **new_values).json()

    assert changed == created | new_values | {
        "monthly_cost": "6.67",
        "yearly_cost": "80.00",
        "next_renewal_date": None,
        "updated_at": changed["updated_at"],
    }

    empty = {"category_id": None, "renewal_date": None, "notes": None}
    emptied = change(ana, created, **empty).json()

    assert emptied == changed | empty | {"updated_at": emptied["updated_at"]}


def test_request_without_fields_changes_nothing(
    ana: TestClient, connection: Connection
) -> None:
    created = create(ana)
    before = read_all_rows(connection)

    assert change(ana, created).json() == created

    assert read_all_rows(connection) == before


def test_order_of_the_list(ana: TestClient) -> None:
    for name, renewal_date, status in [
        ("b paused", "2027-03-11", "paused"),
        ("later", "2027-04-01", "active"),
        ("B same day", "2027-03-20", "active"),
        ("a same day", "2027-02-20", "active"),
        ("A cancelled", None, "cancelled"),
        ("today", "2027-03-10", "active"),
        ("today", "2027-03-10", "active"),
    ]:
        create(ana, service_name=name, renewal_date=renewal_date, status=status)

    listed = ana.get("/subscriptions").json()

    assert [item["service_name"] for item in listed] == [
        "today",
        "today",
        "a same day",
        "B same day",
        "later",
        "A cancelled",
        "b paused",
    ]
    assert listed[0]["id"] < listed[1]["id"]


def test_costs_do_not_depend_on_the_status(app: FastAPI) -> None:
    # Registering succeeds only for a new user, who cannot have subscriptions yet.
    browser = open_browser(app, "costs@example.com")
    costs = {"monthly_cost": "13.00", "yearly_cost": "156.00"}
    created = [
        create(browser, price="3", billing_cycle="weekly", status=status)
        for status in ("active", "paused", "cancelled")
    ]

    listed = {item["id"]: item for item in browser.get("/subscriptions").json()}
    for subscription in created:
        answers = [
            subscription,
            listed[subscription["id"]],
            browser.get(f"/subscriptions/{subscription['id']}").json(),
            change(browser, subscription, notes="New").json(),
        ]
        for answer in answers:
            assert answer["id"] == subscription["id"]
            assert costs.items() <= answer.items()

    # Only the active one of the three subscriptions counts as spending.
    spending = browser.get("/spending").json()
    assert spending["active_subscriptions"] == 1
    assert spending["totals"] == [
        {"currency": "EUR", "monthly": "13.00", "yearly": "156.00"}
    ]


# ---------- Anchor and status ----------


def test_anchor_is_never_replaced(
    app: FastAPI, ana: TestClient, connection: Connection
) -> None:
    created = create(ana)

    for today, next_renewal in [
        (date(2027, 1, 31), "2027-01-31"),
        (date(2027, 2, 1), "2027-02-28"),
        (date(2027, 3, 1), "2027-03-31"),
        (date(2027, 4, 1), "2027-04-30"),
        (date(2028, 2, 1), "2028-02-29"),
    ]:
        app.dependency_overrides[get_today] = lambda today=today: today
        ana.get("/subscriptions")
        answer = change(ana, created, notes=f"Read on {today}").json()

        assert answer["next_renewal_date"] == next_renewal
        assert answer["renewal_date"] == "2027-01-31"
        [row] = read_subscriptions(connection)
        assert row["next_renewal_date"] == date(2027, 1, 31)


def test_all_changes_of_the_status(ana: TestClient) -> None:
    subscription = create(ana)
    statuses = "paused cancelled paused active cancelled active active".split()

    for status in statuses:
        answer = change(ana, subscription, status=status)

        assert answer.status_code == 200
        assert answer.json()["status"] == status
        expected = "2027-03-31" if status == "active" else None
        assert answer.json()["next_renewal_date"] == expected
        assert answer.json()["renewal_date"] == "2027-01-31"


def test_active_subscription_needs_a_renewal_date(
    ana: TestClient, connection: Connection
) -> None:
    active = create(ana)
    paused = create(ana, status="paused", renewal_date=None)
    before = read_all_rows(connection)
    without_date = {key: NETFLIX[key] for key in NETFLIX if key != "renewal_date"}

    answers = [
        ana.post("/subscriptions", json=without_date),
        change(ana, active, renewal_date=None),
        change(ana, paused, status="active"),
        # The valid price must not be saved either.
        change(ana, paused, status="active", price="1"),
    ]

    for answer in answers:
        assert (answer.status_code, answer.json()) == (422, MISSING_DATE)
    assert read_all_rows(connection) == before

    # Both changes together are valid.
    both = change(ana, paused, status="active", renewal_date="2027-03-10")
    assert both.json()["next_renewal_date"] == "2027-03-10"
    assert change(ana, active, status="paused", renewal_date=None).status_code == 200


def test_simultaneous_changes_are_checked_together(
    ana: TestClient, committing_engine: Engine, connection: Connection
) -> None:
    user_id = ana.get("/auth/me").json()["id"]
    paused = create(ana, status="paused")
    both_connected = Barrier(2)

    def try_to_change(changes: dict[str, Any]) -> str:
        try:
            change_subscription(
                committing_engine, user_id, paused["id"], changes, TODAY
            )
        except RenewalDateMissingError:
            return "refused"
        return "saved"

    # Each request opens its connection before one of them continues.
    event.listen(
        committing_engine, "engine_connect", lambda opened: both_connected.wait(3)
    )
    with ThreadPoolExecutor(2) as executor:
        results = executor.map(
            try_to_change, [{"status": "active"}, {"renewal_date": None}]
        )
        assert sorted(results) == ["refused", "saved"]

    [row] = read_subscriptions(connection)
    assert (row["status"], row["next_renewal_date"]) in [
        ("active", date(2027, 1, 31)),
        ("paused", None),
    ]


# ---------- Ownership and deletion ----------


def test_users_cannot_reach_each_others_subscriptions(
    app: FastAPI, ana: TestClient, connection: Connection
) -> None:
    ben = open_browser(app, BEN)
    hers, his, missing = create(ana), create(ben), create(ben)
    assert ben.delete(f"/subscriptions/{missing['id']}").status_code == 204
    before = read_all_rows(connection)

    assert ana.get("/subscriptions").json() == [hers]
    assert ben.get("/subscriptions").json() == [his]
    requests = [("GET", None), ("PATCH", {"price": "1"}), ("PATCH", {})]
    for method, body in [*requests, ("DELETE", None)]:
        # Another user's subscription looks exactly like one that does not exist.
        for subscription in (hers, missing):
            address = f"/subscriptions/{subscription['id']}"
            answer = ben.request(method, address, json=body)
            assert answer.status_code == 404
            assert answer.json() == {"detail": "This subscription does not exist."}
    assert read_all_rows(connection) == before


def test_category_of_another_user_is_refused(
    app: FastAPI, ana: TestClient, connection: Connection
) -> None:
    ben = open_browser(app, BEN)
    hers, missing = create_category(ana), create_category(ben)
    assert ben.delete(f"/categories/{missing}").status_code == 204
    his = create(ben)
    before = read_all_rows(connection)

    for category_id in (hers, missing):
        for answer in (
            ben.post("/subscriptions", json=NETFLIX | {"category_id": category_id}),
            change(ben, his, category_id=category_id),
        ):
            assert answer.status_code == 422
            assert answer.json() == {"detail": "This category does not exist."}
    assert read_all_rows(connection) == before


def test_subscription_is_checked_before_the_category(
    app: FastAPI, ana: TestClient, connection: Connection
) -> None:
    ben = open_browser(app, BEN)
    her_category, missing_category = create_category(ana), create_category(ben)
    assert ben.delete(f"/categories/{missing_category}").status_code == 204
    hers, missing = create(ana, category_id=her_category), create(ben)
    assert ben.delete(f"/subscriptions/{missing['id']}").status_code == 204
    create(ben, category_id=create_category(ben, "Music"))
    before = read_all_rows(connection)

    for subscription in (hers, missing):
        for category_id in (her_category, missing_category):
            answer = change(ben, subscription, category_id=category_id, price="1")
            assert answer.status_code == 404
            assert answer.json() == {"detail": "This subscription does not exist."}
    assert read_all_rows(connection) == before


def test_deletion_includes_reminders_but_nothing_else(
    ana: TestClient, committing_engine: Engine, connection: Connection
) -> None:
    category_id = create_category(ana)
    deleted, kept = [create(ana, category_id=category_id) for _ in range(2)]
    user = ana.get("/auth/me").json()
    with committing_engine.begin() as other_connection:
        rule = insert_row(other_connection, "reminder_rules", rule_values(user))
        for subscription in (deleted, kept):
            row = {"id": subscription["id"], "user_id": user["id"]}
            insert_row(
                other_connection,
                "subscription_reminder_rules",
                connection_values(row, rule),
            )
            insert_row(
                other_connection, "reminder_notifications", notification_values(row)
            )
    before = read_all_rows(connection)

    assert ana.delete(f"/subscriptions/{deleted['id']}").status_code == 204

    after = read_all_rows(connection)
    assert after == {key: row for key, row in before.items() if key in after}
    assert sorted(table for table, _ in before.keys() - after.keys()) == [
        "reminder_notifications",
        "subscription_reminder_rules",
        "subscriptions",
    ]
    assert kept["id"] in [row["id"] for row in read_subscriptions(connection)]
