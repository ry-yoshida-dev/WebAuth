"""Limit on how often something may happen."""

from dataclasses import dataclass
from datetime import timedelta


@dataclass(frozen=True)
class RateLimit:
    """Number of times something may happen within a window.

    Parameters
    ----------
    count : int
        Number of times allowed within the window.
    window : timedelta
        Length of the window, starting at the first event.
    """

    count: int
    window: timedelta

    def __post_init__(self) -> None:
        """Validate the limit."""
        if self.count < 1:
            raise ValueError("count must be at least 1")
        if self.window <= timedelta(0):
            raise ValueError("window must be positive")
