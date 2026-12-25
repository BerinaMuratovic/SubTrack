"""Checks whether the parts the backend depends on are available."""

import logging

from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.database import time_limit

CHECK_TIMEOUT_SECONDS = 4

logger = logging.getLogger(__name__)


def is_database_available(engine: Engine) -> bool:
    """Return whether the database answers a simple query in time."""
    try:
        with time_limit(CHECK_TIMEOUT_SECONDS), engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        # Log only the error type, because the message can contain connection details.
        logger.error("Database check failed: %s", type(error).__name__)
        return False
    return True
