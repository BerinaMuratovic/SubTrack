"""Checks that an open connection leads to the expected local database."""

import psycopg
from psycopg import capabilities
from sqlalchemy import Connection, text
from sqlalchemy.exc import DBAPIError

LOCAL_ADDRESSES = ("127.0.0.1", "::1")


class ConnectionCheckError(Exception):
    """A check failed. The message never contains a connection detail."""


def check_connection(connection: Connection, expected_database: str) -> None:
    """Refuse the connection unless its database name and address are correct.

    Errors are raised after each except block has ended. The original error can
    contain connection details and would otherwise stay attached to the new one.
    """
    database = None
    try:
        database = connection.scalar(text("SELECT current_database()"))
    except DBAPIError:
        pass  # Refused below, because the name is unknown.
    if database != expected_database:
        raise ConnectionCheckError(
            "PostgreSQL did not report the expected database name."
        )

    # PGHOSTADDR can redirect a connection while the configured host still looks
    # correct. Only hostaddr shows the address that is really used.
    address = None
    if capabilities.has_hostaddr():
        try:
            address = connection.connection.driver_connection.info.hostaddr
        except psycopg.Error:
            pass  # Refused below, because the address is unknown.
    if address not in LOCAL_ADDRESSES:
        raise ConnectionCheckError(
            "The connection does not use an approved local address."
        )
