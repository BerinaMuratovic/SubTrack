"""Prepares subtrack_test. pytest loads this file only for the database tests."""

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from sqlalchemy import Connection, Engine, text

from app import main
from app.config import Settings
from tests.conftest import TEST_ENVIRONMENT
from tests.database.helpers import check_tables_are_empty, set_lock_timeout
from tests.safe_test_database import (
    TEST_DATABASE,
    check_settings,
    create_test_database,
    load_settings,
    open_connection,
    open_test_engine,
    rebuild_test_database,
)


@pytest.fixture(scope="session")
def database_settings() -> Iterator[Settings]:
    """Prepare the test database once and provide the real settings.

    pytest runs this before the fixture test_environment, because fixtures for the
    whole session come first. The real settings can therefore still be read here.
    """
    settings = load_settings()
    check_settings(settings)
    with pytest.MonkeyPatch.context() as patch:
        # From now on, code that loads the settings again finds only invented values.
        patch.setitem(Settings.model_config, "env_file", None)
        for name, value in TEST_ENVIRONMENT.items():
            patch.setenv(name, value)
        create_test_database(settings)
        rebuild_test_database(settings)
        yield settings


@pytest.fixture(autouse=True)
def empty_tables(database_settings: Settings) -> None:
    """Stop before a test starts if an earlier test left a row behind.

    pytest runs automatic fixtures before the others with the same scope. This
    connection is therefore closed before the test opens its own.
    """
    with open_connection(database_settings, TEST_DATABASE) as connection:
        check_tables_are_empty(connection)


@pytest.fixture
def connection(database_settings: Settings) -> Iterator[Connection]:
    """Give a test its own checked connection and undo its changes afterwards."""
    with open_connection(database_settings, TEST_DATABASE) as connection:
        yield connection
        connection.rollback()


@pytest.fixture
def committing_engine(database_settings: Settings) -> Iterator[Engine]:
    """Provide an engine for code that saves its own changes, then delete all rows."""
    try:
        with open_test_engine(database_settings) as engine:
            yield engine
    finally:
        with open_connection(database_settings, TEST_DATABASE) as connection:
            set_lock_timeout(connection)
            # Deleting a user also deletes everything that belongs to them.
            connection.execute(text("DELETE FROM users"))
            check_tables_are_empty(connection)
            connection.commit()


@pytest.fixture
def app(committing_engine: Engine, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    """Create the real application with the checked engine for subtrack_test."""
    monkeypatch.setattr(
        main, "create_database_engine", lambda settings: committing_engine
    )
    return main.create_app()
