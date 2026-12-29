"""Tests that the models are registered. They do not need PostgreSQL."""

from app.models import Base


def test_all_tables_are_registered() -> None:
    expected_tables = {
        "users",
        "categories",
        "subscriptions",
        "reminder_rules",
        "subscription_reminder_rules",
        "reminder_notifications",
        "sessions",
    }

    missing_tables = expected_tables - set(Base.metadata.tables)

    assert missing_tables == set()
