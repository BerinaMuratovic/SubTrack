"""Proves that the database tests do not affect each other (I1 and I2 in V3)."""

import pytest
from sqlalchemy import Connection

from app.models import User
from tests.database.helpers import (
    TABLES,
    check_tables_are_empty,
    create_user_with_data,
    find_filled_tables,
    insert_row,
    open_session,
    user_values,
)


def test_i1_check_accepts_empty_tables(connection: Connection) -> None:
    check_tables_are_empty(connection)


def test_i1_check_names_the_table_with_a_row(connection: Connection) -> None:
    insert_row(connection, "users", user_values())
    with pytest.raises(pytest.fail.Exception, match="not empty: users$"):
        check_tables_are_empty(connection)


def test_i1_check_looks_at_all_six_tables(connection: Connection) -> None:
    create_user_with_data(connection)
    assert find_filled_tables(connection) == list(TABLES)


def test_i2_committed_row_disappears_after_rollback(connection: Connection) -> None:
    with open_session(connection) as session:
        session.add(User(**user_values()))
        session.commit()
    assert find_filled_tables(connection) == ["users"]

    # The fixture "connection" does the same after every test.
    connection.rollback()

    assert find_filled_tables(connection) == []
