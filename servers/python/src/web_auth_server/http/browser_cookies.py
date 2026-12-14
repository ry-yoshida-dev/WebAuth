"""Cookies holding the secrets of a browser."""

from datetime import timedelta

from fastapi import Request, Response

from ..auth_settings import AuthSettings
from ..models import BrowserTokens


class BrowserCookies:
    """Reads and writes the cookies holding the secrets of a browser.

    Scripts cannot read them, and browsers do not send them with requests other sites make.

    Parameters
    ----------
    settings : AuthSettings
        Settings of the routes.
    """

    def __init__(self, settings: AuthSettings) -> None:
        self._settings: AuthSettings = settings
        # The prefix makes browsers refuse the cookie from sub-domains and over HTTP, but needs HTTPS.
        prefix: str = "__Host-" if settings.is_https else ""
        self._session: str = f"{prefix}web_auth_session"
        self._pending: str = f"{prefix}web_auth_pending"
        self._state: str = f"{prefix}web_auth_state"

    def tokens(self, request: Request) -> BrowserTokens:
        """Read the tokens of a browser.

        Parameters
        ----------
        request : Request
            Request of the browser.

        Returns
        -------
        BrowserTokens
            The tokens.
        """
        return BrowserTokens(
            session=request.cookies.get(self._session) or None, pending=request.cookies.get(self._pending) or None
        )

    def state(self, request: Request) -> str:
        """Read the secret of the visit to a provider, empty when there is none."""
        return request.cookies.get(self._state, "")

    def write_tokens(self, response: Response, tokens: BrowserTokens) -> None:
        """Write the tokens of a browser, deleting the cookies of the missing ones."""
        self._write(response, self._session, tokens.session, self._settings.session_lifetime)
        self._write(response, self._pending, tokens.pending, self._settings.pending_lifetime)

    def write_state(self, response: Response, state: str | None) -> None:
        """Write the secret of a visit to a provider, or delete it when None."""
        self._write(response, self._state, state, self._settings.authorization_lifetime)

    def _write(self, response: Response, name: str, value: str | None, lifetime: timedelta) -> None:
        response.set_cookie(
            name,
            value or "",
            max_age=0 if value is None else int(lifetime.total_seconds()),
            path="/",
            secure=self._settings.is_https,
            httponly=True,
            samesite="lax",
        )
