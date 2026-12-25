"""Creates the FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the application, reading the settings from .env unless given."""
    if settings is None:
        settings = Settings()

    app = FastAPI(title="SubTrack API")

    # Browsers may call the API only from the configured frontend addresses.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET"],
    )

    return app
