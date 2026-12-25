"""Handles requests to the health endpoint."""

from fastapi import APIRouter, Request, Response, status

from app.services.health import is_database_available

router = APIRouter()


@router.get(
    "/health",
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database unavailable"}},
)
def get_health(request: Request, response: Response) -> dict[str, str]:
    """Report whether the backend and the database are available."""
    if is_database_available(request.app.state.engine):
        return {"status": "ok", "database": "ok"}

    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"status": "error", "database": "unavailable"}
