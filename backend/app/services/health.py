"""Checks whether the parts the backend depends on are available."""

import logging

from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


def is_database_available(engine: Engine) -> bool:
    """Return whether the database answers a simple query."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        # Log only the error type, because the message can contain connection details.
        logger.error("Database check failed: %s", type(error).__name__)
        return False
    return True
