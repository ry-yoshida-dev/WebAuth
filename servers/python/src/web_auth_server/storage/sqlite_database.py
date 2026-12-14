"""Connection to a SQLite file shared by the stores."""

import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from threading import Lock

_SCHEMA: str = """
CREATE TABLE IF NOT EXISTS accounts (
    account_id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT
);
CREATE TABLE IF NOT EXISTS identities (
    provider_id TEXT NOT NULL,
    subject TEXT NOT NULL,
    account_id TEXT NOT NULL REFERENCES accounts (account_id) ON DELETE CASCADE,
    label TEXT NOT NULL,
    PRIMARY KEY (provider_id, subject),
    UNIQUE (account_id, provider_id)
);
CREATE TABLE IF NOT EXISTS expiring_values (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    expires_at REAL NOT NULL,
    group_name TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS expiring_values_expires_at ON expiring_values (expires_at);
CREATE INDEX IF NOT EXISTS expiring_values_group_name ON expiring_values (group_name);
"""


class SqliteDatabase:
    """Connection to a SQLite file shared by the stores.

    Parameters
    ----------
    path : Path | None
        File to open, created when missing, or None to keep everything in memory.
    """

    def __init__(self, path: Path | None) -> None:
        self._lock: Lock = Lock()
        self._connection: sqlite3.Connection = sqlite3.connect(
            ":memory:" if path is None else path, check_same_thread=False, isolation_level=None
        )
        self._connection.execute("PRAGMA journal_mode = WAL")
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.executescript(_SCHEMA)

    @contextmanager
    def transaction(self) -> Generator[sqlite3.Connection]:
        """Run statements as one transaction, undone when an error leaves the block.

        Yields
        ------
        sqlite3.Connection
            Connection to run the statements on.
        """
        with self._lock:
            self._connection.execute("BEGIN IMMEDIATE")
            try:
                yield self._connection
            except BaseException:
                self._connection.execute("ROLLBACK")
                raise
            self._connection.execute("COMMIT")

    def close(self) -> None:
        """Close the file."""
        with self._lock:
            self._connection.close()
