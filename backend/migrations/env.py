"""Connects Alembic to the backend settings and the database."""

from logging.config import fileConfig

from alembic import context
from alembic.util import CommandError
from sqlalchemy import Connection

from app.config import Settings
from app.database import create_database_engine
from app.models import Base

# Describes the tables of all models, so that Alembic can compare them with the database.
target_metadata = Base.metadata


def run_with_connection(connection: Connection) -> None:
    """Run the Alembic command through an open connection."""
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


def run_with_settings() -> None:
    """Connect with the backend settings and run the Alembic command."""
    if context.config.config_file_name is not None:
        # Keep existing loggers active. By default, they would be switched off.
        fileConfig(context.config.config_file_name, disable_existing_loggers=False)
    engine = create_database_engine(Settings())
    try:
        with engine.connect() as connection:
            run_with_connection(connection)
    finally:
        engine.dispose()


if context.is_offline_mode():
    raise CommandError("The option --sql is not supported in this project.")

provided_connection = context.config.attributes.get("connection")
if provided_connection is None:
    run_with_settings()
else:
    run_with_connection(provided_connection)
