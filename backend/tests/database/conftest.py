"""Prepares subtrack_test. pytest loads this file only for the database tests."""

from collections.abc import Iterator

import pytest
from sqlalchemy import Connection

from app.config import Settings
from tests.conftest import TEST_ENVIRONMENT
from tests.safe_test_database import (
    TEST_DATABASE,
    check_settings,
    create_test_database,
    load_settings,
    open_connection,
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


@pytest.fixture
def connection(database_settings: Settings) -> Iterator[Connection]:
    """Give a test its own checked connection and undo its changes afterwards."""
    with open_connection(database_settings, TEST_DATABASE) as connection:
        yield connection
        connection.rollback()
