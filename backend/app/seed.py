"""Adds invented sample data to the development database: python -m app.seed

This file also contains the safeguards that the migration command uses: opening the
checked connection, the only commit, and messages without connection details.
"""

import logging
import os
import sys
import warnings
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import Any

import psycopg
from psycopg.pq import TransactionStatus
from sqlalchemy import Connection, Engine, func, insert, select, text
from sqlalchemy.exc import DBAPIError

from app.config import Settings
from app.connection_checks import ConnectionCheckError, check_connection
from app.database import create_database_engine
from app.models import (
    Base,
    Category,
    ReminderNotification,
    ReminderRule,
    Subscription,
    SubscriptionReminderRule,
    User,
)

# The approved target (D18). Settings are compared with it, but never change it.
APPROVED_DATABASE = "subtrack"
APPROVED_HOSTS = ("127.0.0.1", "localhost")
# Always used for connecting, so that the name localhost is not looked up.
CONNECTION_ADDRESS = "127.0.0.1"


# ---------- Opening the checked connection ----------


class RefusedError(Exception):
    """A check of the target failed. The message is a fixed text without values."""


def load_settings() -> Settings:
    try:
        return Settings()
    except ValueError:  # Includes the errors of Pydantic.
        raise RefusedError(
            "The settings are missing or invalid. Compare .env with .env.example."
        ) from None


def check_target(settings: Settings) -> None:
    """Compare the settings with the approved target. The database name comes first."""
    if settings.postgres_db != APPROVED_DATABASE:
        raise RefusedError("POSTGRES_DB is not the approved database name.")
    if settings.postgres_host not in APPROVED_HOSTS:
        raise RefusedError("POSTGRES_HOST is not an approved local host.")


def check_environment() -> None:
    """Refuse every PG* variable, because it could redirect or change the connection."""
    for name in sorted(os.environ):
        if name.startswith("PG"):
            raise RefusedError(f"The environment variable {name} is set.")


@contextmanager
def open_development_connection() -> Iterator[Connection]:
    """Open one connection and provide it only after all checks have passed."""
    settings = load_settings()
    check_target(settings)
    check_environment()
    engine = create_database_engine(
        settings.model_copy(update={"postgres_host": CONNECTION_ADDRESS})
    )
    try:
        connection = _connect(engine)
        try:
            try:
                check_connection(connection, APPROVED_DATABASE)
            except ConnectionCheckError as error:
                raise RefusedError(str(error)) from None
            yield connection
        finally:
            connection.close()
    finally:
        # Close the connection completely instead of keeping it in the pool.
        engine.dispose()


def _connect(engine: Engine) -> Connection:
    try:
        return engine.connect()
    except (DBAPIError, psycopg.Error):
        raise RefusedError(
            "Could not connect to PostgreSQL. Check that the database is running and "
            "that POSTGRES_USER, POSTGRES_PASSWORD and POSTGRES_PORT are correct."
        ) from None


# ---------- The commit ----------


@dataclass
class Progress:
    """What the command knows about its commit. Failure messages depend on this."""

    # A step that is named in the message if it fails.
    step: str | None = None
    started: bool = False
    confirmed: bool = False
    # Before the commit, the transaction had ended unexpectedly or was not clear.
    unclear: bool = False


class CommitRefusedError(Exception):
    """The transaction was not open and healthy, so COMMIT was not sent."""


def read_transaction_status(connection: Connection) -> TransactionStatus:
    """Return the state that Psycopg reports. This sends nothing to PostgreSQL."""
    return connection.connection.driver_connection.info.transaction_status


def commit_once(connection: Connection, progress: Progress) -> None:
    """Commit an open transaction. Nothing else in the application code does this."""
    in_transaction = connection.in_transaction()
    status = read_transaction_status(connection)
    if not in_transaction or status != TransactionStatus.INTRANS:
        # A failed transaction or a lost connection saves nothing without a commit.
        # In every other state, it is unknown how the transaction ended.
        progress.unclear = not in_transaction or status not in (
            TransactionStatus.INERROR,
            TransactionStatus.UNKNOWN,
        )
        raise CommitRefusedError
    progress.started = True
    connection.commit()
    progress.confirmed = True


# ---------- Safe output ----------

# Messages of these libraries can contain connection details.
PROTECTED_LOGGERS = ("psycopg", "sqlalchemy", "alembic", "pydantic_settings")
UNPROCESSED_NOTE = "Note: A library message could not be processed."


def describe_entry(source: str, severity: str, error_type: type | None) -> str:
    suffix = f" ({error_type.__name__})" if error_type else ""
    return f"Note: {source} reported {severity}{suffix}."


def describe_record(record: logging.LogRecord) -> str:
    """Describe a log message without ever building its original text."""
    error_type = None
    if record.exc_info:
        error_type = record.exc_info[0]
    elif isinstance(record.args, tuple):
        errors = [value for value in record.args if isinstance(value, BaseException)]
        error_type = type(errors[0]) if errors else None
    severity = "an error" if record.levelno >= logging.ERROR else "a warning"
    return describe_entry(record.name.partition(".")[0], severity, error_type)


class SafeCollector(logging.Handler):
    """Receives library messages and keeps only their source, severity and type."""

    def __init__(self, progress: Progress) -> None:
        super().__init__(logging.WARNING)
        self.notes: list[str] = []
        # Something was reported after the confirmed commit.
        self.after_commit = False
        self._progress = progress

    def emit(self, record: logging.LogRecord) -> None:
        self._collect(lambda: describe_record(record))

    def show_warning(
        self, message: Warning | str, category: type[Warning], *args: Any, **kwargs: Any
    ) -> None:
        """Replace warnings.showwarning."""
        self._collect(lambda: describe_entry("Python", "a warning", category))

    def report_unraisable(self, unraisable: Any) -> None:
        """Replace sys.unraisablehook, which reports errors in memory cleanup."""
        self._collect(
            lambda: describe_entry("Python", "an error", unraisable.exc_type)
        )

    def handleError(self, record: logging.LogRecord) -> None:
        """Replace Python's version, which prints the original message."""
        self.notes.append(UNPROCESSED_NOTE)

    def _collect(self, describe: Callable[[], str]) -> None:
        if self._progress.confirmed:
            self.after_commit = True
        try:
            note = describe()
        except Exception:
            note = UNPROCESSED_NOTE
        self.notes.append(note)


@contextmanager
def protect_output(collector: SafeCollector) -> Iterator[None]:
    """Send library messages only to the collector and restore everything at the end."""
    parents = [logging.getLogger(name) for name in PROTECTED_LOGGERS]
    prefixes = tuple(f"{name}." for name in PROTECTED_LOGGERS)
    children = [
        logger
        for name, logger in list(logging.root.manager.loggerDict.items())
        # Python also stores placeholders for names without a logger.
        if name.startswith(prefixes) and isinstance(logger, logging.Logger)
    ]
    originals = [
        (logger, logger.handlers, logger.propagate) for logger in parents + children
    ]
    original_showwarning = warnings.showwarning
    original_unraisablehook = sys.unraisablehook
    try:
        for logger in parents:
            logger.handlers = [collector]
            logger.propagate = False
        for logger in children:
            logger.handlers = []
            logger.propagate = True
        warnings.showwarning = collector.show_warning
        sys.unraisablehook = collector.report_unraisable
        yield
    finally:
        for logger, handlers, propagate in originals:
            logger.handlers = handlers
            logger.propagate = propagate
        warnings.showwarning = original_showwarning
        sys.unraisablehook = original_unraisablehook


def describe_failure(progress: Progress, problem: BaseException | None) -> str:
    """Return the message for a failure. It depends only on what is remembered."""
    if isinstance(problem, RefusedError):
        return f"Refused: {problem} Nothing was changed."
    error_type = f" ({type(problem).__name__})" if problem is not None else ""
    if progress.confirmed:
        return (
            "The changes were saved, but the command did not finish "
            f"normally{error_type}."
        )
    if progress.started or progress.unclear:
        return (
            f"Failed{error_type}. The result is uncertain: either everything or "
            "nothing was saved. Do not run the command again. Check the database first."
        )
    if isinstance(problem, SampleDataError):
        return f"Failed: {problem} Everything was undone."
    step = f" during {progress.step}" if progress.step else ""
    return f"Failed{step}{error_type}. Everything was undone."


def show(lines: Sequence[str]) -> None:
    print("\n".join(lines), flush=True)


def show_failure(lines: Sequence[str]) -> None:
    """Use the error output only if the normal output does not work."""
    try:
        show(lines)
    except Exception:
        with suppress(Exception):
            print("\n".join(lines), file=sys.stderr, flush=True)


# ---------- Running a command ----------


def run_command(
    change: Callable[[Connection, Progress], Any],
    describe_success: Callable[[Any], list[str]],
) -> int:
    """Make one change in the development database and return the exit code.

    The change receives the checked connection. It must not commit or roll back. Its
    result is passed on to describe_success.
    """
    progress = Progress()
    collector = SafeCollector(progress)
    problem: BaseException | None = None
    try:
        with protect_output(collector), open_development_connection() as connection:
            try:
                result = change(connection, progress)
                progress.step = None
                commit_once(connection, progress)
            except BaseException as error:
                problem = error
                if not progress.started:
                    with suppress(Exception):
                        connection.rollback()
                raise
    except BaseException as error:  # Includes KeyboardInterrupt, raised by Ctrl+C.
        # An error while closing must not replace the original one.
        if problem is None:
            problem = error

    if problem is None and not collector.after_commit:
        try:
            show([*describe_success(result), *collector.notes])
            return 0
        except BaseException as error:
            problem = error
    show_failure([describe_failure(progress, problem), *collector.notes])
    return 1


# ---------- Sample data ----------

# Not a valid hash, so nobody can log in as a sample user (R33).
SAMPLE_PASSWORD_HASH = "!seed-user-cannot-log-in"


# These classes are read-only. A renewal is given in days after the day on which the
# sample subscription was created.


@dataclass(frozen=True)
class SampleNotification:
    days_before: int
    renewal_in_days: int
    status: str


@dataclass(frozen=True)
class SampleSubscription:
    marker: str
    service_name: str
    price: Decimal
    currency: str
    billing_cycle: str
    status: str
    renewal_in_days: int | None
    category: str | None
    rules: tuple[int, ...] = ()
    notifications: tuple[SampleNotification, ...] = ()


@dataclass(frozen=True)
class SampleUser:
    email: str
    categories: tuple[str, ...]
    rules: tuple[int, ...]
    subscriptions: tuple[SampleSubscription, ...]


SAMPLE_DATA = (
    SampleUser(
        email="seed.ana@example.com",
        categories=("Streaming", "Productivity"),
        rules=(7, 1),
        subscriptions=(
            SampleSubscription(
                marker="[seed:ana-video]",
                service_name="Example Video",
                price=Decimal("9.99"),
                currency="EUR",
                billing_cycle="monthly",
                status="active",
                renewal_in_days=7,
                category="Streaming",
                rules=(7, 1),
                notifications=(
                    SampleNotification(7, renewal_in_days=7, status="sent"),
                    SampleNotification(1, renewal_in_days=7, status="pending"),
                ),
            ),
            SampleSubscription(
                marker="[seed:ana-music]",
                service_name="Example Music",
                price=Decimal("59.99"),
                currency="EUR",
                billing_cycle="yearly",
                status="active",
                renewal_in_days=30,
                category="Streaming",
                rules=(7,),
            ),
            SampleSubscription(
                marker="[seed:ana-news]",
                service_name="Example News",
                price=Decimal("2.50"),
                currency="EUR",
                billing_cycle="weekly",
                status="active",
                renewal_in_days=3,
                category=None,
                rules=(1,),
                # Belongs to the previous renewal.
                notifications=(
                    SampleNotification(1, renewal_in_days=-4, status="failed"),
                ),
            ),
            SampleSubscription(
                marker="[seed:ana-notes]",
                service_name="Example Notes",
                price=Decimal("12.00"),
                currency="USD",
                billing_cycle="quarterly",
                status="paused",
                renewal_in_days=None,
                category="Productivity",
            ),
        ),
    ),
    SampleUser(
        email="seed.ben@example.com",
        categories=("Streaming", "Fitness"),
        rules=(3,),
        subscriptions=(
            SampleSubscription(
                marker="[seed:ben-video]",
                service_name="Example Video",
                price=Decimal("19.90"),
                currency="BAM",
                billing_cycle="monthly",
                status="active",
                renewal_in_days=14,
                category="Streaming",
                rules=(3,),
                notifications=(
                    SampleNotification(3, renewal_in_days=14, status="pending"),
                ),
            ),
            SampleSubscription(
                marker="[seed:ben-gym]",
                service_name="Example Gym",
                price=Decimal("25.00"),
                currency="BAM",
                billing_cycle="monthly",
                status="cancelled",
                renewal_in_days=None,
                category="Fitness",
            ),
        ),
    ),
)


class SampleDataError(Exception):
    """Existing rows are not clear. The message is a fixed text without values."""


def add_sample_data(
    connection: Connection, data: tuple[SampleUser, ...]
) -> dict[str, int]:
    """Insert only the missing sample rows and return how many each table received.

    This function never updates, deletes, commits or rolls back.
    """
    added = {
        model.__tablename__: 0
        for model in (
            User,
            Category,
            Subscription,
            ReminderRule,
            SubscriptionReminderRule,
            ReminderNotification,
        )
    }

    def add(model: type[Base], **values: Any) -> int:
        """Insert one row and return the first column of its primary key."""
        result = connection.execute(insert(model.__table__).values(**values))
        added[model.__tablename__] += 1
        return result.inserted_primary_key[0]

    # created_at uses the same now(), so both always belong to the same day.
    today = connection.scalar(text("SELECT (now() AT TIME ZONE 'UTC')::date"))

    user_ids: dict[str, int] = {}
    for user in data:
        user_ids[user.email] = _find_user(connection, user) or add(
            User, email=user.email, password_hash=SAMPLE_PASSWORD_HASH
        )

    category_ids: dict[tuple[str, str], int] = {}
    for user in data:
        user_id = user_ids[user.email]
        for name in user.categories:
            existing = connection.scalar(
                select(Category.id).where(
                    Category.user_id == user_id,
                    func.lower(Category.name) == name.lower(),
                )
            )
            category_ids[user.email, name] = existing or add(
                Category, user_id=user_id, name=name
            )

    rule_ids: dict[tuple[str, int], int] = {}
    for user in data:
        user_id = user_ids[user.email]
        for days_before in user.rules:
            existing = connection.scalar(
                select(ReminderRule.id).where(
                    ReminderRule.user_id == user_id,
                    ReminderRule.days_before == days_before,
                )
            )
            rule_ids[user.email, days_before] = existing or add(
                ReminderRule, user_id=user_id, days_before=days_before
            )

    # Each sample subscription with its owner. The following steps need both.
    samples = [(user, sample) for user in data for sample in user.subscriptions]

    subscription_ids: dict[str, int] = {}
    for user, sample in samples:
        user_id = user_ids[user.email]
        renewal_date = None
        if sample.renewal_in_days is not None:
            renewal_date = today + timedelta(days=sample.renewal_in_days)
        category_id = None
        if sample.category is not None:
            category_id = category_ids[user.email, sample.category]
        subscription_ids[sample.marker] = _find_subscription(
            connection, user_id, sample.marker
        ) or add(
            Subscription,
            user_id=user_id,
            category_id=category_id,
            service_name=sample.service_name,
            price=sample.price,
            currency=sample.currency,
            billing_cycle=sample.billing_cycle,
            next_renewal_date=renewal_date,
            status=sample.status,
            notes=f"Sample data. Keep this marker: {sample.marker}",
        )

    for user, sample in samples:
        subscription_id = subscription_ids[sample.marker]
        for days_before in sample.rules:
            rule_id = rule_ids[user.email, days_before]
            existing = connection.scalar(
                select(SubscriptionReminderRule.subscription_id).where(
                    SubscriptionReminderRule.subscription_id == subscription_id,
                    SubscriptionReminderRule.reminder_rule_id == rule_id,
                )
            )
            if existing is None:
                add(
                    SubscriptionReminderRule,
                    subscription_id=subscription_id,
                    reminder_rule_id=rule_id,
                    user_id=user_ids[user.email],
                )

    for _, sample in samples:
        subscription_id = subscription_ids[sample.marker]
        for notification in sample.notifications:
            _add_notification(connection, add, subscription_id, notification)

    return added


def _find_user(connection: Connection, user: SampleUser) -> int | None:
    row = connection.execute(
        select(User.id, User.password_hash).where(User.email == user.email)
    ).one_or_none()
    if row is None:
        return None
    if row.password_hash != SAMPLE_PASSWORD_HASH:
        raise SampleDataError("The email of a sample user belongs to another account.")
    return row.id


def _find_subscription(
    connection: Connection, user_id: int, marker: str
) -> int | None:
    """Find a sample subscription by its marker. Other text in the notes is allowed."""
    ids = connection.scalars(
        select(Subscription.id).where(
            Subscription.user_id == user_id,
            # Unlike LIKE, strpos treats no character as a placeholder.
            func.strpos(Subscription.notes, marker) > 0,
        )
    ).all()
    if len(ids) > 1:
        raise SampleDataError("Several subscriptions contain the same sample marker.")
    return ids[0] if ids else None


def _add_notification(
    connection: Connection,
    add: Callable[..., int],
    subscription_id: int,
    notification: SampleNotification,
) -> None:
    """Add a notification, unless one for the same renewal and days exists."""
    # The day of creation never changes, unlike today and next_renewal_date.
    created_on = connection.scalar(
        text(
            "SELECT (created_at AT TIME ZONE 'UTC')::date "
            "FROM subscriptions WHERE id = :id"
        ),
        {"id": subscription_id},
    )
    renewal_date = created_on + timedelta(days=notification.renewal_in_days)
    existing = connection.scalar(
        select(ReminderNotification.id).where(
            ReminderNotification.subscription_id == subscription_id,
            ReminderNotification.renewal_date == renewal_date,
            ReminderNotification.days_before == notification.days_before,
        )
    )
    if existing is not None:
        return
    sent_at = None
    if notification.status == "sent":
        # Midnight in UTC on the day of the reminder.
        sent_at = connection.scalar(
            text(
                "SELECT (CAST(:renewal_date AS date) - CAST(:days_before AS integer))"
                "::timestamp AT TIME ZONE 'UTC'"
            ),
            {"renewal_date": renewal_date, "days_before": notification.days_before},
        )
    add(
        ReminderNotification,
        subscription_id=subscription_id,
        renewal_date=renewal_date,
        days_before=notification.days_before,
        status=notification.status,
        sent_at=sent_at,
    )


# ---------- The seed command ----------


def describe_added_rows(added: dict[str, int]) -> list[str]:
    counts = [f"  {table}: {count}" for table, count in added.items()]
    return ["The sample data is complete. Added rows:", *counts]


def main() -> int:
    return run_command(
        lambda connection, progress: add_sample_data(connection, SAMPLE_DATA),
        describe_added_rows,
    )


if __name__ == "__main__":
    sys.exit(main())
