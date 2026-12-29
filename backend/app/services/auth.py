"""Registers, logs in and logs out users, and finds the user of a session.

The email and password must already have been checked and prepared by the caller.
"""

import secrets
from dataclasses import dataclass, field
from datetime import timedelta
from hashlib import sha256

from sqlalchemy import Engine, delete, func, insert, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import database_session
from app.models import User, UserSession
from app.services.passwords import hash_password, is_password_correct

SESSION_LENGTH = timedelta(days=7)


class EmailAlreadyRegisteredError(Exception):
    """Another account already uses this email."""


class WrongLoginDataError(Exception):
    """The email or password is wrong. It never says which one."""


@dataclass(frozen=True)
class Account:
    id: int
    email: str


@dataclass(frozen=True)
class NewLogin:
    account: Account
    # Left out when the object is printed, so that it cannot reach a log this way.
    token: str = field(repr=False)


def register(
    engine: Engine, email: str, password: str, old_token: str | None
) -> NewLogin:
    """Create a user and log them in, or change nothing."""
    # Slow on purpose, so it happens before a database connection is used.
    password_hash = hash_password(password)
    token = create_token()
    try:
        with database_session(engine) as session:
            user = User(email=email, password_hash=password_hash)
            session.add(user)
            session.flush()  # Sends the INSERT, so that PostgreSQL chooses the ID.
            account = Account(user.id, user.email)
            _replace_session(session, account.id, old_token, token)
    except IntegrityError as error:
        diagnostics = getattr(error.orig, "diag", None)
        if getattr(diagnostics, "constraint_name", None) != "uq_users_email":
            raise
    else:
        return NewLogin(account, token)
    # Raised here, because the original error contains the email.
    raise EmailAlreadyRegisteredError


def log_in(
    engine: Engine, email: str, password: str, old_token: str | None
) -> NewLogin:
    """Check the login data and start a session, or change nothing."""
    with database_session(engine) as session:
        user = session.execute(
            select(User.id, User.email, User.password_hash).where(User.email == email)
        ).one_or_none()

    # The connection has been returned before this slow step.
    stored_hash = None if user is None else user.password_hash
    if not is_password_correct(password, stored_hash) or user is None:
        raise WrongLoginDataError

    token = create_token()
    with database_session(engine) as session:
        session.execute(
            delete(UserSession).where(
                UserSession.user_id == user.id, UserSession.expires_at <= func.now()
            )
        )
        _replace_session(session, user.id, old_token, token)
    return NewLogin(Account(user.id, user.email), token)


def log_out(engine: Engine, token: str) -> None:
    """End this session. An unknown token is not an error."""
    with database_session(engine) as session:
        _delete_session(session, token)


def find_account(engine: Engine, token: str) -> Account | None:
    """Return the account of a session, or None if it is unknown or expired."""
    with database_session(engine) as session:
        row = session.execute(
            select(User.id, User.email)
            .join(UserSession, UserSession.user_id == User.id)
            .where(
                UserSession.token_hash == hash_token(token),
                UserSession.expires_at > func.now(),
            )
        ).one_or_none()
    return None if row is None else Account(row.id, row.email)


def create_token() -> str:
    """Return a new random token made of 32 bytes."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def _replace_session(
    session: Session, user_id: int, old_token: str | None, token: str
) -> None:
    """End the previous session of this browser, if any, and start a new one."""
    if old_token is not None:
        _delete_session(session, old_token)
    session.execute(
        insert(UserSession).values(
            user_id=user_id,
            token_hash=hash_token(token),
            # Only PostgreSQL's clock decides when a session starts and ends.
            expires_at=func.now() + SESSION_LENGTH,
        )
    )


def _delete_session(session: Session, token: str) -> None:
    session.execute(
        delete(UserSession).where(UserSession.token_hash == hash_token(token))
    )
