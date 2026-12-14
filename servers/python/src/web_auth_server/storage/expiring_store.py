"""Where short-lived values are kept."""

from abc import ABC, abstractmethod
from datetime import datetime


class ExpiringStore(ABC):
    """Where short-lived values are kept: sessions, sign-ups in progress, reset links and counters.

    Keys never contain a usable secret, only its hash. Methods are called from several threads at once.
    """

    @abstractmethod
    def put(self, key: str, value: str, expires_at: datetime, group: str = "") -> None:
        """Keep a value until a time, replacing the one under the same key.

        Parameters
        ----------
        key : str
            Key of the value.
        value : str
            The value.
        expires_at : datetime
            Time from which the value is gone.
        group : str
            Name by which several values can be deleted together.
        """

    @abstractmethod
    def get(self, key: str) -> str | None:
        """Read a value, or None when there is none or it expired."""

    @abstractmethod
    def take(self, key: str) -> str | None:
        """Read and delete a value atomically, so that only one caller receives it."""

    @abstractmethod
    def delete_group(self, group: str) -> None:
        """Delete every value of a group."""

    @abstractmethod
    def increment(self, key: str, expires_at: datetime) -> int:
        """Add one to a counter atomically.

        Parameters
        ----------
        key : str
            Key of the counter.
        expires_at : datetime
            Time from which the counter starts again, used only when this call starts it.

        Returns
        -------
        int
            The count, this call included.
        """
