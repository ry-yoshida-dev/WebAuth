# storage

## Overview

Where users and short-lived values are kept. The abstract stores can be implemented for another database.

## Components

| Component | Responsibility |
|-----------|----------------|
| [account_conflict_error.py](account_conflict_error.py) | Error raised when an email address or an external account is in use |
| [account_store.py](account_store.py) | Where registered users are kept |
| [expiring_store.py](expiring_store.py) | Where short-lived values are kept |
| [sqlite_account_store.py](sqlite_account_store.py) | Users kept in SQLite |
| [sqlite_database.py](sqlite_database.py) | Connection to a SQLite file shared by the stores |
| [sqlite_expiring_store.py](sqlite_expiring_store.py) | Short-lived values kept in SQLite |
