"""Creates the FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings
from app.database import create_database_engine
from app.routes import health


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the application, reading the settings from .env unless given."""
    if settings is None:
        settings = Settings()

    app = FastAPI(title="SubTrack API")

    # Shared by all requests. No connection is opened here.
    app.state.engine = create_database_engine(settings)

    # Browsers may call the API only from the configured frontend addresses.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET"],
    )

    app.include_router(health.router)

    return app
