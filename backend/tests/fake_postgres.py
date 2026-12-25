"""A small stand-in for PostgreSQL that can stop answering or answer slowly.

It understands only the messages that SQLAlchemy and Psycopg send for a simple
query. This lets the tests use real connections without PostgreSQL.
"""

import socket
import struct
import threading
import time
from typing import BinaryIO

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


class FakePostgres:
    """Listens on a free local port until stop is called."""

    def __init__(self) -> None:
        self.connection_count = 0
        # Seconds to wait before each answer.
        self.delay = 0.0
        self._running = threading.Event()
        self._running.set()
        self._pause_end = 0.0
        self._clients: list[socket.socket] = []
        self._listener = socket.create_server(("127.0.0.1", 0), backlog=50)
        self.port: int = self._listener.getsockname()[1]
        threading.Thread(target=self._accept, daemon=True).start()

    def pause(self) -> None:
        """Keep all connections open, but stop answering."""
        self._pause_end = time.monotonic() + MAX_PAUSE_SECONDS
        self._running.clear()

    def resume(self) -> None:
        self._running.set()

    def stop(self) -> None:
        self.resume()
        self._listener.close()
        for client in self._clients:
            client.close()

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
                self._log_in(client, stream)
                self._answer_queries(client, stream)
        except (OSError, struct.error):
            pass  # The client closed the connection.

    def _log_in(self, client: socket.socket, stream: BinaryIO) -> None:
        """Accept any user without asking for a password."""
        while True:
            size, code = struct.unpack("!ii", stream.read(8))
            stream.read(size - 8)
            if code not in ENCRYPTION_REQUESTS:
                break
            client.sendall(b"N")
        accepted = message(b"R", struct.pack("!i", 0))
        settings = message(b"S", b"server_version\x0017.0\x00")
        settings += message(b"S", b"client_encoding\x00UTF8\x00")
        self._send(client, accepted + settings + message(b"Z", b"I"))

    def _answer_queries(self, client: socket.socket, stream: BinaryIO) -> None:
        state = b"I"  # I: no transaction, T: inside a transaction
        reply = b""
        while kind := stream.read(1):
            (size,) = struct.unpack("!i", stream.read(4))
            body = stream.read(size - 4)
            if kind == b"X":  # The client says goodbye.
                return
            if kind == b"Q":  # A simple query, answered at once.
                command = body.rstrip(b"\x00").split()[0].upper()
                if command in (b"BEGIN", b"ROLLBACK"):
                    state = b"T" if command == b"BEGIN" else b"I"
                    reply = message(b"C", command + b"\x00")
                else:
                    value = answer_for(body)
                    reply = self._columns() + message(
                        b"D", struct.pack("!hi", 1, len(value)) + value
                    )
                    reply += message(b"C", b"SELECT 1\x00")
            # A query with parameters arrives in steps and ends with S. It finds no rows.
            elif kind == b"P":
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
