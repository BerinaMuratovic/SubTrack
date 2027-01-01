"""Tests the spending endpoint together with subtrack_test (V6 and V7)."""

from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.database.browsers import open_browser

ANA = "ana@example.com"
BEN = "ben@example.com"
NO_SPENDING = {"active_subscriptions": 0, "totals": [], "categories": []}


def create_category(browser: TestClient, name: str) -> int:
    response = browser.post("/categories", json={"name": name})
    assert response.status_code == 201
    return response.json()["id"]


def create(
    browser: TestClient, price: str, billing_cycle: str = "monthly", **fields: Any
) -> str:
    """Create a subscription and return its address."""
    values = {
        "service_name": "Netflix",
        "price": price,
        "currency": "EUR",
        "billing_cycle": billing_cycle,
        "renewal_date": "2027-01-31",
    }
    response = browser.post("/subscriptions", json=values | fields)
    assert response.status_code == 201
    return f"/subscriptions/{response.json()['id']}"


def read(browser: TestClient) -> dict[str, Any]:
    response = browser.get("/spending")
    assert response.status_code == 200
    return response.json()


def group(
    category_id: int | None, name: str | None, currency: str, monthly: str, yearly: str
) -> dict[str, Any]:
    return {
        "category_id": category_id,
        "category_name": name,
        "currency": currency,
        "monthly": monthly,
        "yearly": yearly,
    }


def test_example_from_the_requirements(app: FastAPI) -> None:
    browser = open_browser(app, ANA)
    streaming = create_category(browser, "Streaming")
    create_category(browser, "Unused")
    # The renewal date does not matter, whether it is in the past or in the future.
    create(browser, "12.99", category_id=streaming, renewal_date="2000-01-01")
    create(browser, "3.00", "weekly", category_id=streaming, renewal_date="2100-12-31")
    create(browser, "10.00", "quarterly", currency="BAM")

    assert read(browser) == {
        "active_subscriptions": 3,
        "totals": [
            {"currency": "BAM", "monthly": "3.33", "yearly": "40.00"},
            {"currency": "EUR", "monthly": "25.99", "yearly": "311.88"},
        ],
        "categories": [
            group(streaming, "Streaming", "EUR", "25.99", "311.88"),
            group(None, None, "BAM", "3.33", "40.00"),
        ],
    }


def test_only_own_active_subscriptions_count(app: FastAPI) -> None:
    ana, ben = open_browser(app, ANA), open_browser(app, BEN)
    hers, his = create_category(ana, "Music"), create_category(ben, "Music")
    create(ana, "1", category_id=hers)
    create(ben, "20", category_id=his)
    create(ben, "300")
    for status in ("paused", "cancelled"):
        create(ana, "4000", category_id=hers, status=status)

    assert read(ana) == {
        "active_subscriptions": 1,
        "totals": [{"currency": "EUR", "monthly": "1.00", "yearly": "12.00"}],
        "categories": [group(hers, "Music", "EUR", "1.00", "12.00")],
    }
    assert read(ben) == {
        "active_subscriptions": 2,
        "totals": [{"currency": "EUR", "monthly": "320.00", "yearly": "3840.00"}],
        "categories": [
            group(his, "Music", "EUR", "20.00", "240.00"),
            group(None, None, "EUR", "300.00", "3600.00"),
        ],
    }


def test_no_active_subscriptions(app: FastAPI) -> None:
    ana, ben = open_browser(app, ANA), open_browser(app, BEN)
    assert read(ana) == NO_SPENDING

    create(ana, "5", status="paused")
    create(ben, "5")

    assert read(ana) == NO_SPENDING


def test_spending_follows_every_change(app: FastAPI) -> None:
    browser = open_browser(app, ANA)
    music = create_category(browser, "Music")
    address = create(browser, "5", category_id=music)

    assert browser.patch(address, json={"price": "6"}).status_code == 200
    in_music = group(music, "Music", "EUR", "6.00", "72.00")
    assert read(browser)["categories"] == [in_music]

    assert browser.patch(address, json={"status": "paused"}).status_code == 200
    assert read(browser) == NO_SPENDING

    assert browser.patch(address, json={"status": "active"}).status_code == 200
    assert browser.delete(f"/categories/{music}").status_code == 204
    without_category = group(None, None, "EUR", "6.00", "72.00")
    assert read(browser)["categories"] == [without_category]

    assert browser.delete(address).status_code == 204
    assert read(browser) == NO_SPENDING
