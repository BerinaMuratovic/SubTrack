"""A small stand-in for PostgreSQL that can stop answering or answer slowly.

It understands only the messages that SQLAlchemy and Psycopg send for a simple
query. This lets the tests use real connections without PostgreSQL.
"""

import socket
import struct
import threading
import time
from collections.abc import Callable, Collection
from contextlib import suppress
from typing import Any, BinaryIO

import pytest
from psycopg import generators
from psycopg.conninfo import conninfo_to_dict

# Requests for encryption, which the server declines.
ENCRYPTION_REQUESTS = (80877103, 80877104)
# A pause ends by itself, so that a failing test cannot hang forever.
MAX_PAUSE_SECONDS = 8


def message(kind: bytes, body: bytes = b"") -> bytes:
    """Build a message: its type, its length and its content."""
    return kind + struct.pack("!i", len(body) + 4) + body


def answer_for(query: bytes) -> bytes:
    """Return the single value that answers a query."""
    query = query.lower()
    if b"version()" in query:
        return b"PostgreSQL 17.0"
    if b"standard_conforming_strings" in query:
        return b"on"
    return b"1"


class PortNotAllowedError(Exception):
    """A test tried to use a port that does not belong to it."""


class PortProtection:
    """Blocks connections to all other ports before they are opened."""

    def __init__(
        self, allowed_ports: Collection[int], connect_start: Callable[[str], Any]
    ) -> None:
        self.blocked_count = 0
        self._allowed_ports = {str(port) for port in allowed_ports}
        self._connect_start = connect_start

    def connect_start(self, conninfo: str) -> Any:
        """Replace the function with which Psycopg opens every connection."""
        # A missing port is None and therefore also blocked.
        if conninfo_to_dict(conninfo).get("port") not in self._allowed_ports:
            self.blocked_count += 1
            raise PortNotAllowedError("This port does not belong to the test.")
        return self._connect_start(conninfo)


def allow_only_ports(
    monkeypatch: pytest.MonkeyPatch, ports: Collection[int]
) -> PortProtection:
    """Protect the real database, whose port is also in the invented settings."""
    protection = PortProtection(ports, generators.connect_start)
    monkeypatch.setattr(generators, "connect_start", protection.connect_start)
    return protection


class FakePostgres:
    """Listens on a local port until stop is called. Port 0 means any free port."""

    def __init__(self, address: str = "127.0.0.1", port: int = 0) -> None:
        self.connection_count = 0
        # Seconds to wait before each answer.
        self.delay = 0.0
        # The reported name. Without one, every query gets the simple answers above.
        self.database_name: str | None = None
        # Used only with a database name: subtrack_test does not exist yet.
        self.test_database_is_missing = False
        self.refuse_login = False
        # Close the connection after receiving COMMIT, without an answer.
        self.close_on_commit = False
        # Each received command, and whether it arrived inside a transaction.
        self.commands: list[tuple[str, bool]] = []
        self._running = threading.Event()
        self._running.set()
        self._pause_end = 0.0
        self._clients: list[socket.socket] = []
        self._listener = socket.create_server((address, port), backlog=50)
        self.port: int = self._listener.getsockname()[1]
        threading.Thread(target=self._accept, daemon=True).start()

    @property
    def open_connection_count(self) -> int:
        """Count the connections that are still open."""
        return sum(client.fileno() != -1 for client in self._clients)

    def pause(self) -> None:
        """Keep all connections open, but stop answering."""
        self._pause_end = time.monotonic() + MAX_PAUSE_SECONDS
        self._running.clear()

    def resume(self) -> None:
        self._running.set()

    def stop(self) -> None:
        self.resume()
        # On Linux, closing alone does not end a waiting accept, so the port would
        # still answer once. Other systems do not need this and report an error.
        with suppress(OSError):
            self._listener.shutdown(socket.SHUT_RDWR)
        self._listener.close()
        for client in self._clients:
            client.close()

    def disconnect_clients(self) -> None:
        """End all open connections at once, but keep listening.

        Closing the sockets, as in stop, is not enough. Python keeps a socket open
        while another thread is still reading from it. After shutdown alone, that
        thread can still receive data on Windows.
        """
        for client in self._clients:
            with suppress(OSError):
                client.shutdown(socket.SHUT_RDWR)
            # Separate, so that the socket is also closed if shutdown fails. detach
            # gives up Python's control, so that closing works at once.
            with suppress(OSError):
                socket.close(client.detach())

    def _accept(self) -> None:
        while True:
            try:
                client, _ = self._listener.accept()
            except OSError:
                return  # The server was stopped.
            self.connection_count += 1
            self._clients.append(client)
            threading.Thread(target=self._serve, args=(client,), daemon=True).start()

    def _send(self, client: socket.socket, data: bytes) -> None:
        time.sleep(self.delay)
        self._running.wait(max(0.0, self._pause_end - time.monotonic()))
        client.sendall(data)

    def _serve(self, client: socket.socket) -> None:
        try:
            with client, client.makefile("rb") as stream:
                if self._log_in(client, stream):
                    self._answer_queries(client, stream)
        except (OSError, struct.error):
            pass  # The client closed the connection.

    def _log_in(self, client: socket.socket, stream: BinaryIO) -> bool:
        """Accept any user without asking for a password, unless told to refuse."""
        while True:
            size, code = struct.unpack("!ii", stream.read(8))
            body = stream.read(size - 8)
            if code not in ENCRYPTION_REQUESTS:
                break
            client.sendall(b"N")
        if self.refuse_login:
            # Like PostgreSQL, the error contains the username.
            parts = body.split(b"\x00")
            user = dict(zip(parts[::2], parts[1::2])).get(b"user", b"")
            text = b'password authentication failed for user "' + user + b'"'
            fields = b"SFATAL\x00VFATAL\x00C28P01\x00M" + text + b"\x00\x00"
            self._send(client, message(b"E", fields))
            return False
        accepted = message(b"R", struct.pack("!i", 0))
        settings = message(b"S", b"server_version\x0017.0\x00")
        settings += message(b"S", b"client_encoding\x00UTF8\x00")
        self._send(client, accepted + settings + message(b"Z", b"I"))
        return True

    def _answer_for(self, query: bytes) -> bytes:
        """Answer like a server with a database name, if one was selected."""
        if self.database_name is not None:
            lower = query.lower()
            if b"current_database()" in lower:
                return self.database_name.encode()
            if b"from pg_database" in lower:
                return b"0" if self.test_database_is_missing else b"1"
            if b"transaction isolation level" in lower:
                return b"read committed"
        return answer_for(query)

    def _record(self, query: bytes, state: bytes) -> None:
        self.commands.append((query.decode(), state == b"T"))

    def _answer_queries(self, client: socket.socket, stream: BinaryIO) -> None:
        state = b"I"  # I: no transaction, T: inside a transaction
        reply = b""
        while kind := stream.read(1):
            (size,) = struct.unpack("!i", stream.read(4))
            body = stream.read(size - 4)
            if kind == b"X":  # The client says goodbye.
                return
            if kind == b"Q":  # A simple query, answered at once.
                query = body.rstrip(b"\x00")
                self._record(query, state)
                command = query.split()[0].upper()
                if command == b"COMMIT" and self.close_on_commit:
                    return
                if command in (b"BEGIN", b"COMMIT", b"ROLLBACK"):
                    state = b"T" if command == b"BEGIN" else b"I"
                    reply = message(b"C", command + b"\x00")
                elif command in (b"CREATE", b"DROP"):  # These return no rows.
                    reply = message(b"C", command + b"\x00")
                else:
                    value = self._answer_for(body)
                    reply = self._columns() + message(
                        b"D", struct.pack("!hi", 1, len(value)) + value
                    )
                    reply += message(b"C", b"SELECT 1\x00")
            # A query with parameters arrives in steps and ends with S. It finds no rows.
            elif kind == b"P":
                self._record(body.split(b"\x00")[1], state)  # After the name.
                reply += message(b"1")
            elif kind == b"B":
                reply += message(b"2")
            elif kind == b"D":
                reply += self._columns()
            elif kind == b"E":
                reply += message(b"C", b"SELECT 0\x00")
            if kind in (b"Q", b"S"):
                self._send(client, reply + message(b"Z", state))
                reply = b""

    @staticmethod
    def _columns() -> bytes:
        """Describe a result with one text column."""
        text_column = struct.pack("!ihihih", 0, 0, 25, -1, -1, 0)
        return message(b"T", struct.pack("!h", 1) + b"value\x00" + text_column)
