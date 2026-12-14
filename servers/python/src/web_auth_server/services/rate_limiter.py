"""Counting of events that may only happen so often."""

from datetime import UTC, datetime

from ..auth_error import AuthError
from ..auth_error_code import AuthErrorCode
from ..rate_limit import RateLimit
from ..storage import ExpiringStore
from .secret import hash_secret


class RateLimiter:
    """Counts events that may only happen so often.

    Parameters
    ----------
    store : ExpiringStore
        Where the counts are kept.
    """

    def __init__(self, store: ExpiringStore) -> None:
        self._store: ExpiringStore = store

    def count(self, event: str, subject: str, limit: RateLimit) -> None:
        """Count an event before letting it happen.

        Parameters
        ----------
        event : str
            What happens.
        subject : str
            Whom or what it happens to, such as an email address.
        limit : RateLimit
            How often it may happen to the same subject.

        Raises
        ------
        AuthError
            If it happened too often.
        """
        if self._store.increment(self._key(event, subject), datetime.now(UTC) + limit.window) > limit.count:
            raise AuthError(AuthErrorCode.RATE_LIMITED)

    def reset(self, event: str, subject: str) -> None:
        """Forget the events counted for a subject.

        Parameters
        ----------
        event : str
            What happened.
        subject : str
            Whom or what it happened to.
        """
        self._store.take(self._key(event, subject))

    @staticmethod
    def _key(event: str, subject: str) -> str:
        return f"rate:{event}:{hash_secret(subject)}"
