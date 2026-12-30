"""Handles registration, login, logout and reading your own account."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.dependencies import SESSION_COOKIE, CurrentUser, SessionToken
from app.schemas import AccountResponse, LoginInput, RegistrationInput
from app.services import auth

router = APIRouter(prefix="/auth")


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=AccountResponse,
    responses={status.HTTP_409_CONFLICT: {"description": "Email already registered"}},
)
def register(
    data: RegistrationInput, token: SessionToken, request: Request, response: Response
) -> auth.Account:
    """Create an account and log in."""
    try:
        new_login = auth.register(
            request.app.state.engine,
            data.email,
            data.password.get_secret_value(),
            token,
        )
    except auth.EmailAlreadyRegisteredError:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "This email is already registered."
        ) from None
    _send_login(request, response, new_login)
    return new_login.account


@router.post(
    "/login",
    response_model=AccountResponse,
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Wrong login data"}},
)
def log_in(
    data: LoginInput, token: SessionToken, request: Request, response: Response
) -> auth.Account:
    """Log in with an existing account."""
    try:
        new_login = auth.log_in(
            request.app.state.engine,
            data.email,
            data.password.get_secret_value(),
            token,
        )
    except auth.WrongLoginDataError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "The email or password is wrong."
        ) from None
    _send_login(request, response, new_login)
    return new_login.account


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def log_out(token: SessionToken, request: Request, response: Response) -> None:
    """End the current session. This also succeeds without a valid session."""
    if token is not None:
        auth.log_out(request.app.state.engine, token)
    response.delete_cookie(SESSION_COOKIE, **_cookie_properties(request))


@router.get(
    "/me",
    response_model=AccountResponse,
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Not logged in"}},
)
def read_own_account(user: CurrentUser, response: Response) -> auth.Account:
    """Return the account of the logged-in user."""
    _forbid_storing(response)
    return user


def _send_login(request: Request, response: Response, new_login: auth.NewLogin) -> None:
    """Send the token in the cookie. Call this only after everything was saved."""
    _forbid_storing(response)
    response.set_cookie(
        SESSION_COOKIE,
        new_login.token,
        max_age=int(auth.SESSION_LENGTH.total_seconds()),
        **_cookie_properties(request),
    )


def _cookie_properties(request: Request) -> dict[str, str | bool]:
    return {
        "path": "/",
        # JavaScript cannot read the cookie.
        "httponly": True,
        # Other websites cannot send it with requests that change data.
        "samesite": "lax",
        "secure": request.app.state.settings.session_cookie_secure,
    }


def _forbid_storing(response: Response) -> None:
    """Tell the browser not to keep a copy of account data."""
    response.headers["Cache-Control"] = "no-store"
