from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from web_auth_server import AccountConflictError, Identity, SqliteAccountStore, SqliteDatabase, SqliteExpiringStore

LATER = datetime.now(UTC) + timedelta(hours=1)
PAST = datetime.now(UTC) - timedelta(seconds=1)
IDENTITY = Identity(provider_id="google", subject="1", label="a")


def test_values_expire_and_are_taken_once() -> None:
    store = SqliteExpiringStore(SqliteDatabase(None))
    store.put("a", "1", LATER)
    store.put("b", "2", PAST)
    assert (store.get("a"), store.get("b"), store.take("b")) == ("1", None, None)
    assert (store.take("a"), store.take("a")) == ("1", None)


def test_counters_start_again_after_expiring() -> None:
    store = SqliteExpiringStore(SqliteDatabase(None))
    assert [store.increment("a", LATER) for _ in range(3)] == [1, 2, 3]
    assert [store.increment("b", PAST) for _ in range(2)] == [1, 1]


def test_a_group_is_deleted_together() -> None:
    store = SqliteExpiringStore(SqliteDatabase(None))
    store.put("a", "1", LATER, "g")
    store.put("b", "2", LATER, "other")
    store.delete_group("g")
    assert (store.get("a"), store.get("b")) == (None, "2")


def test_users_survive_a_restart(tmp_path: Path) -> None:
    database = SqliteDatabase(tmp_path / "auth.db")
    account = SqliteAccountStore(database).create("a@example.com", None, IDENTITY)
    database.close()
    assert SqliteAccountStore(SqliteDatabase(tmp_path / "auth.db")).find_by_identity("google", "1") == account


def test_a_refused_registration_leaves_nothing_behind() -> None:
    store = SqliteAccountStore(SqliteDatabase(None))
    store.create("a@example.com", None, IDENTITY)
    with pytest.raises(AccountConflictError):
        store.create("b@example.com", None, IDENTITY)
    assert store.find_by_email("b@example.com") is None
