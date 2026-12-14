"""Users kept in SQLite."""

import sqlite3
from typing import override
from uuid import uuid4

from ..models import Account, Identity
from .account_conflict_error import AccountConflictError
from .account_store import AccountStore
from .sqlite_database import SqliteDatabase


class SqliteAccountStore(AccountStore):
    """Users kept in SQLite.

    Parameters
    ----------
    database : SqliteDatabase
        Database to keep them in.
    """

    def __init__(self, database: SqliteDatabase) -> None:
        self._database: SqliteDatabase = database

    @override
    def create(self, email: str, password_hash: str | None, identity: Identity | None) -> Account:
        account_id: str = uuid4().hex
        try:
            with self._database.transaction() as connection:
                connection.execute("INSERT INTO accounts VALUES (?, ?, ?)", (account_id, email, password_hash))
                if identity is not None:
                    self._insert_identity(connection, account_id, identity)
        except sqlite3.IntegrityError as error:
            raise AccountConflictError from error
        return Account(account_id, email, password_hash, () if identity is None else (identity,))

    @override
    def find(self, account_id: str) -> Account | None:
        return self._find("SELECT * FROM accounts WHERE account_id = ?", (account_id,))

    @override
    def find_by_email(self, email: str) -> Account | None:
        return self._find("SELECT * FROM accounts WHERE email = ?", (email,))

    @override
    def find_by_identity(self, provider_id: str, subject: str) -> Account | None:
        return self._find(
            "SELECT accounts.* FROM accounts JOIN identities USING (account_id) WHERE provider_id = ? AND subject = ?",
            (provider_id, subject),
        )

    @override
    def set_password(self, account_id: str, password_hash: str) -> None:
        with self._database.transaction() as connection:
            connection.execute(
                "UPDATE accounts SET password_hash = ? WHERE account_id = ?",
                (password_hash, account_id),
            )

    @override
    def add_identity(self, account_id: str, identity: Identity) -> None:
        try:
            with self._database.transaction() as connection:
                self._insert_identity(connection, account_id, identity)
        except sqlite3.IntegrityError as error:
            raise AccountConflictError from error

    @override
    def remove_identity(self, account_id: str, provider_id: str) -> bool:
        with self._database.transaction() as connection:
            account: Account | None = self._read(
                connection, "SELECT * FROM accounts WHERE account_id = ?", (account_id,)
            )
            if account is None or not account.has_provider(provider_id):
                return True
            if account.password_hash is None and len(account.identities) == 1:
                return False
            connection.execute(
                "DELETE FROM identities WHERE account_id = ? AND provider_id = ?",
                (account_id, provider_id),
            )
            return True

    def _find(self, query: str, parameters: tuple[str, ...]) -> Account | None:
        with self._database.transaction() as connection:
            return self._read(connection, query, parameters)

    @staticmethod
    def _read(connection: sqlite3.Connection, query: str, parameters: tuple[str, ...]) -> Account | None:
        row: tuple[str, str, str | None] | None = connection.execute(query, parameters).fetchone()
        if row is None:
            return None
        identities: list[tuple[str, str, str]] = connection.execute(
            "SELECT provider_id, subject, label FROM identities WHERE account_id = ? ORDER BY provider_id",
            (row[0],),
        ).fetchall()
        return Account(
            *row,
            tuple(
                Identity(provider_id=provider_id, subject=subject, label=label)
                for provider_id, subject, label in identities
            ),
        )

    @staticmethod
    def _insert_identity(connection: sqlite3.Connection, account_id: str, identity: Identity) -> None:
        connection.execute(
            "INSERT INTO identities (provider_id, subject, account_id, label) VALUES (?, ?, ?, ?)",
            (identity.provider_id, identity.subject, account_id, identity.label),
        )
