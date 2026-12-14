"""Short-lived values kept in SQLite."""

import time
from datetime import datetime
from typing import override

from .expiring_store import ExpiringStore
from .sqlite_database import SqliteDatabase


class SqliteExpiringStore(ExpiringStore):
    """Short-lived values kept in SQLite.

    Parameters
    ----------
    database : SqliteDatabase
        Database to keep them in.
    """

    def __init__(self, database: SqliteDatabase) -> None:
        self._database: SqliteDatabase = database

    @override
    def put(self, key: str, value: str, expires_at: datetime, group: str = "") -> None:
        with self._database.transaction() as connection:
            connection.execute("DELETE FROM expiring_values WHERE expires_at <= ?", (time.time(),))
            connection.execute(
                "INSERT OR REPLACE INTO expiring_values VALUES (?, ?, ?, ?)",
                (key, value, expires_at.timestamp(), group),
            )

    @override
    def get(self, key: str) -> str | None:
        with self._database.transaction() as connection:
            row: tuple[str] | None = connection.execute(
                "SELECT value FROM expiring_values WHERE key = ? AND expires_at > ?", (key, time.time())
            ).fetchone()
        return None if row is None else row[0]

    @override
    def take(self, key: str) -> str | None:
        with self._database.transaction() as connection:
            row: tuple[str, float] | None = connection.execute(
                "DELETE FROM expiring_values WHERE key = ? RETURNING value, expires_at", (key,)
            ).fetchone()
        return None if row is None or row[1] <= time.time() else row[0]

    @override
    def delete_group(self, group: str) -> None:
        with self._database.transaction() as connection:
            connection.execute("DELETE FROM expiring_values WHERE group_name = ?", (group,))

    @override
    def increment(self, key: str, expires_at: datetime) -> int:
        with self._database.transaction() as connection:
            connection.execute("DELETE FROM expiring_values WHERE expires_at <= ?", (time.time(),))
            row: tuple[str] = connection.execute(
                "INSERT INTO expiring_values VALUES (?, '1', ?, '') "
                + "ON CONFLICT (key) DO UPDATE SET value = CAST(value AS INTEGER) + 1 RETURNING value",
                (key, expires_at.timestamp()),
            ).fetchone()
        return int(row[0])
