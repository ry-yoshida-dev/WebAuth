"""Secrets a browser holds in its cookies."""

from dataclasses import dataclass


@dataclass(frozen=True)
class BrowserTokens:
    """Secrets a browser holds in its cookies, which decide the screen it sees.

    Parameters
    ----------
    session : str | None
        Token of the sign-in, or None when signed out.
    pending : str | None
        Token of the sign-up in progress, or None when there is none.
    """

    session: str | None = None
    pending: str | None = None
