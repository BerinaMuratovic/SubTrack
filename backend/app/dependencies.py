"""Checks that endpoints use before they do their own work."""

from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import Depends, HTTPException, Path, Request, Response, status

from app.schemas import MAX_ID
from app.services.auth import Account, find_account

SESSION_COOKIE = "subtrack_session"
# These methods only read data.
READING_METHODS = ("GET", "HEAD", "OPTIONS")


def check_origin(request: Request) -> None:
    """Refuse a request that can change data if it comes from another website.

    A missing header is accepted, but does not prove that the request is safe.
    """
    if request.method in READING_METHODS:
        return
    origin = request.headers.get("Origin")
    if origin is not None and origin not in request.app.state.settings.cors_origins:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "This website may not send this request."
        )


def get_session_token(request: Request) -> str | None:
    """Return the token from the session cookie, if there is one."""
    return request.cookies.get(SESSION_COOKIE)


SessionToken = Annotated[str | None, Depends(get_session_token)]


def get_current_user(request: Request, token: SessionToken) -> Account:
    """Return the logged-in user. Every protected endpoint must use this.

    The user comes only from the session, never from an ID in the request.
    """
    account = None if token is None else find_account(request.app.state.engine, token)
    if account is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "You are not logged in.")
    return account


CurrentUser = Annotated[Account, Depends(get_current_user)]

# The ID of a record in the address of a request.
RecordId = Annotated[int, Path(ge=1, le=MAX_ID)]


def get_today() -> date:
    """Return the current date in UTC. Tests replace this with a fixed date."""
    return datetime.now(UTC).date()


Today = Annotated[date, Depends(get_today)]


def forbid_storing(response: Response) -> None:
    """Tell the browser not to keep a copy of the user's data."""
    response.headers["Cache-Control"] = "no-store"
