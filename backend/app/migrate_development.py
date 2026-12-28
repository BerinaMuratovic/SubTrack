"""Applies the migrations to the development database: python -m app.migrate_development

The checks of the target, the commit and the messages come from app/seed.py.
"""

import io
import sys
from collections.abc import Callable
from pathlib import Path

from alembic import command
from alembic.config import Config
from psycopg.pq import TransactionStatus
from sqlalchemy import Connection

from app.seed import Progress, read_transaction_status, run_command

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


class MissingTransactionError(Exception):
    """Without an open transaction, Alembic or PostgreSQL would save at once."""


def apply_migrations(
    connection: Connection, report_step: Callable[[str], None] = lambda step: None
) -> None:
    """Run the upgrade and Alembic's check inside the open transaction.

    This function never commits, rolls back or opens a connection. Errors of Alembic
    are passed on unchanged.
    """
    if (
        not connection.in_transaction()
        or read_transaction_status(connection) != TransactionStatus.INTRANS
    ):
        raise MissingTransactionError
    config = Config(
        ALEMBIC_INI,
        # Alembic reports success here, although nothing is saved yet.
        stdout=io.StringIO(),
        # env.py uses this connection and does not load the settings.
        attributes={"connection": connection},
    )
    report_step("the upgrade")
    command.upgrade(config, "head")
    report_step("Alembic's check")
    command.check(config)


def change(connection: Connection, progress: Progress) -> None:
    def report_step(step: str) -> None:
        progress.step = step

    apply_migrations(connection, report_step)


def describe_success(_: None) -> list[str]:
    return [
        "All checks of the target passed.",
        "The upgrade succeeded.",
        "Alembic's check found no new operations.",
    ]


def main() -> int:
    return run_command(change, describe_success)


if __name__ == "__main__":
    sys.exit(main())
