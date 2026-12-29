"""Compares the migrations with the requirements and the models.

M1 to M5b come from V3 of Phase 2, and M6 from V3 of Phase 3.

Alembic uses the checked connection of the test and its open transaction. The fixture
rolls everything back afterwards, including removed tables and alembic_version.
"""

import pytest
from alembic import command
from sqlalchemy import Connection, text

from app.models import Base
from tests.database.expected_schema import EXPECTED_SCHEMA
from tests.database.helpers import (
    TABLES,
    Description,
    check_same_description,
    check_tables_are_empty,
    create_user_with_data,
    find_differences,
    find_filled_tables,
    read_all_rows,
    read_description,
    read_existing_tables,
    set_lock_timeout,
)
from tests.database.test_rebuild import read_objects, read_versions
from tests.safe_test_database import alembic_config, upgrade_to_head

PRICE_CHECK = "ck_subscriptions_price_finite_non_negative"


@pytest.fixture(autouse=True)
def lock_timeout(connection: Connection) -> None:
    set_lock_timeout(connection)


def downgrade_to_base(connection: Connection) -> None:
    """Undo all migrations inside the open transaction of the connection."""
    command.downgrade(alembic_config(connection), "base")


def expected_description() -> Description:
    """Arrange the expected schema like the result of read_description."""
    kinds = {"PRIMARY": "p", "FOREIGN": "f", "UNIQUE": "u"}
    description: Description = {}
    for table, expected in EXPECTED_SCHEMA.items():
        for name, column in expected.columns.items():
            description[table, "column", name] = (
                column.type,
                column.required,
                column.default,
                # PostgreSQL's letter for GENERATED ALWAYS AS IDENTITY is "a".
                "a" if column.identity else "",
            )
        for name, definition in expected.keys.items():
            kind = kinds[definition.split()[0]]
            description[table, "constraint", name] = (kind, definition)
        for name in expected.checks:
            description[table, "constraint", name] = ("c",)
        for name, definition in expected.indexes.items():
            description[table, "index", name] = (definition,)
    return description


def prepare_for_requirements(description: Description) -> Description:
    """Leave out what expected_schema.py deliberately does not contain."""
    prepared = {}
    for (table, kind, name), values in description.items():
        if kind == "index" and (table, "constraint", name) in description:
            # PostgreSQL created this index itself for a primary key or unique rule.
            continue
        if kind == "constraint" and values[0] == "c":
            # PostgreSQL rewrites the conditions, so only the name is compared.
            values = ("c",)
        prepared[table, kind, name] = values
    return prepared


def check_is_complete(description: Description) -> None:
    """Confirm that a description contains all tables and their CHECK rules."""
    assert {table for table, _, _ in description} == set(TABLES)
    checks = {
        (table, name)
        for (table, kind, name), values in description.items()
        if kind == "constraint" and values[0] == "c"
    }
    assert checks == {
        (table, name)
        for table, expected in EXPECTED_SCHEMA.items()
        for name in expected.checks
    }


def test_m1_downgrade_removes_all_tables(connection: Connection) -> None:
    assert read_existing_tables(connection) == set(TABLES)

    downgrade_to_base(connection)

    assert read_existing_tables(connection) == set()


def test_m2_migration_can_be_applied_again(connection: Connection) -> None:
    before = read_description(connection)
    check_is_complete(before)

    downgrade_to_base(connection)
    assert read_existing_tables(connection) == set()
    upgrade_to_head(connection)

    check_same_description(before, read_description(connection))


def test_m3_database_matches_the_requirements(connection: Connection) -> None:
    actual = prepare_for_requirements(read_description(connection))
    check_same_description(expected_description(), actual)


def test_m4_alembic_finds_no_differences(connection: Connection) -> None:
    # Raises an error that lists the differences. It does not compare the conditions
    # of CHECK constraints or default values. M3, M5a and test_rules.py cover those.
    command.check(alembic_config(connection))


def test_m5a_migration_and_models_create_the_same_schema(
    connection: Connection,
) -> None:
    check_tables_are_empty(connection)
    from_migration = read_description(connection)

    downgrade_to_base(connection)
    assert read_existing_tables(connection) == set()
    # Without checkfirst=False, SQLAlchemy would silently skip a leftover table.
    Base.metadata.create_all(connection, checkfirst=False)
    from_models = read_description(connection)

    check_is_complete(from_migration)
    check_is_complete(from_models)
    check_same_description(from_migration, from_models)


def test_m5b_comparison_detects_a_changed_condition(connection: Connection) -> None:
    original = read_description(connection)

    savepoint = connection.begin_nested()
    try:
        connection.execute(
            text(f"ALTER TABLE subscriptions DROP CONSTRAINT {PRICE_CHECK}")
        )
        connection.execute(
            text(
                f"ALTER TABLE subscriptions ADD CONSTRAINT {PRICE_CHECK} "
                "CHECK (price >= 0)"
            )
        )
        differences = find_differences(original, read_description(connection))
    finally:
        savepoint.rollback()

    assert list(differences) == [("subscriptions", "constraint", PRICE_CHECK)]
    check_same_description(original, read_description(connection))


def test_m6_sessions_migration_changes_nothing_else(connection: Connection) -> None:
    old_tables = [table for table in TABLES if table != "sessions"]
    create_user_with_data(connection)
    rows = read_all_rows(connection, old_tables)
    assert {table for table, _ in rows} == set(old_tables)

    command.downgrade(alembic_config(connection), "0001")
    assert read_versions(connection) == ["0001"]
    assert read_existing_tables(connection) == set(old_tables)
    assert read_all_rows(connection, old_tables) == rows
    objects = read_objects(connection)
    description = read_description(connection)

    upgrade_to_head(connection)
    assert read_versions(connection) == ["0002"]
    assert read_existing_tables(connection) == set(TABLES)
    assert read_all_rows(connection, old_tables) == rows
    # Only the six old tables contain rows, so the new table is empty.
    assert find_filled_tables(connection) == old_tables
    # The same OIDs prove that no existing table was built again.
    assert objects.items() <= read_objects(connection).items()
    assert description.items() <= read_description(connection).items()

    command.downgrade(alembic_config(connection), "0001")
    assert read_versions(connection) == ["0001"]
    assert read_all_rows(connection, old_tables) == rows
    assert read_objects(connection) == objects
    check_same_description(description, read_description(connection))
