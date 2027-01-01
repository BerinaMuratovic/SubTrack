"""Creates the FastAPI application."""

import logging

from fastapi import Depends, FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import InterfaceError, OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from app.config import Settings
from app.database import create_database_engine
from app.dependencies import check_origin
from app.routes import auth, categories, health, spending, subscriptions

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the application, reading the settings from .env unless given."""
    if settings is None:
        settings = Settings()

    # Every endpoint uses check_origin, including those of later phases.
    app = FastAPI(title="SubTrack API", dependencies=[Depends(check_origin)])
    app.state.settings = settings

    # Shared by all requests. No connection is opened here.
    app.state.engine = create_database_engine(settings)

    # Browsers may call the API only from the configured frontend addresses.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET"],
    )

    app.add_exception_handler(RequestValidationError, answer_invalid_input)
    for error in (OperationalError, InterfaceError, PoolTimeoutError):
        app.add_exception_handler(error, answer_database_unavailable)

    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(categories.router)
    app.include_router(subscriptions.router)
    app.include_router(spending.router)

    return app


def answer_invalid_input(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    """Name the problems. FastAPI's own answer would repeat the password."""
    problems = [{"loc": item["loc"], "msg": item["msg"]} for item in error.errors()]
    return JSONResponse(
        {"detail": problems}, status_code=status.HTTP_422_UNPROCESSABLE_CONTENT
    )


def answer_database_unavailable(request: Request, error: Exception) -> JSONResponse:
    # Log only the error type, because the message can contain connection details.
    logger.error("Database request failed: %s", type(error).__name__)
    return JSONResponse(
        {"detail": "The database is unavailable."},
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
    )
