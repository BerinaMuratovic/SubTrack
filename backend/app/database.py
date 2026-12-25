"""Configures the connection to PostgreSQL."""

from sqlalchemy import URL, Engine, create_engine

from app.config import Settings

CONNECT_TIMEOUT_SECONDS = 3


def create_database_engine(settings: Settings) -> Engine:
    """Create the engine that manages database connections.

    This does not connect yet. The first connection is opened when it is needed,
    so the backend can start while the database is unavailable.
    """
    # URL.create handles special characters and hides the password when printed.
    url = URL.create(
        drivername="postgresql+psycopg",
        username=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
        host=settings.postgres_host,
        port=settings.postgres_port,
        database=settings.postgres_db,
    )
    return create_engine(
        url,
        # Replace connections that broke, for example after a database restart.
        pool_pre_ping=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )
