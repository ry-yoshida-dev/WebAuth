"""Access to an application running on the user's own machine."""

import secrets
from http import HTTPMethod, HTTPStatus
from typing import ClassVar
from urllib.parse import quote, urlsplit

from starlette.datastructures import URL
from starlette.requests import HTTPConnection
from starlette.responses import PlainTextResponse, RedirectResponse
from starlette.status import WS_1008_POLICY_VIOLATION
from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.websockets import WebSocketClose

from .http.connection_kind import ConnectionKind


class AccessGuard:
    """ASGI middleware letting only browsers that opened the address with the access token use the application.

    It suits an application one user starts on their own machine, which needs no accounts. A request presenting the
    token gets it as an HTTP-only, ``SameSite=Lax`` cookie and is redirected to the same address without it. Every other
    request, and every WebSocket, must carry the cookie. Pages of other sites therefore cannot use the application,
    neither by posting forms to it nor by rebinding their domain name to this machine.

    Browsers send the cookie from pages on any port of the same host, so every WebSocket and every request that can
    change state must also come from a page of this server: its ``Origin`` header, when present, must name the host and
    port the request was sent to.

    Parameters
    ----------
    app : ASGIApp
        Application served to the requests carrying the token.
    token : str
        Secret of this run of the server, for example from `new_token`.
    cookie_name : str
        Name of the cookie keeping the token. Applications on several ports of a host share its cookies, so give each a
        name of its own.
    forbidden_message : str
        Text shown to browsers without the token.

    Raises
    ------
    ValueError
        If the token or the name of the cookie is empty.
    """

    TOKEN_PARAMETER: ClassVar[str] = "token"
    FORBIDDEN_MESSAGE: ClassVar[str] = (
        "Open the address this application printed when it was started; it carries the access token."
    )
    CROSS_ORIGIN_MESSAGE: ClassVar[str] = "Requests from pages of other origins are refused."
    SAFE_METHODS: ClassVar[frozenset[HTTPMethod]] = frozenset({HTTPMethod.GET, HTTPMethod.HEAD, HTTPMethod.OPTIONS})

    def __init__(self, app: ASGIApp, token: str, cookie_name: str, forbidden_message: str = FORBIDDEN_MESSAGE) -> None:
        if not token:
            raise ValueError("The access token must not be empty.")
        if not cookie_name:
            raise ValueError("The name of the cookie must not be empty.")
        self._app: ASGIApp = app
        self._token: str = token
        self._cookie_name: str = cookie_name
        self._forbidden_message: str = forbidden_message

    @staticmethod
    def new_token() -> str:
        """Create a random token for one run of a server."""
        return secrets.token_urlsafe(32)

    @classmethod
    def address(cls, origin: str, token: str) -> str:
        """Build the address that lets a browser in.

        Parameters
        ----------
        origin : str
            Origin of the server, for example ``http://127.0.0.1:8000``.
        token : str
            Token the server is guarded with.

        Returns
        -------
        str
            The address, carrying the token.
        """
        return f"{origin}/?{cls.TOKEN_PARAMETER}={quote(token, safe='')}"

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Serve a request carrying the token, and refuse any other HTTP request or WebSocket.

        Parameters
        ----------
        scope : Scope
            Scope of the ASGI connection.
        receive : Receive
            Channel the connection is read from.
        send : Send
            Channel the connection is answered on.
        """
        match ConnectionKind(scope["type"]):
            case ConnectionKind.LIFESPAN:
                await self._app(scope, receive, send)
            case ConnectionKind.HTTP:
                answer: ASGIApp = self._http_answer(HTTPConnection(scope), scope["method"])
                await answer(scope, receive, send)
            case ConnectionKind.WEBSOCKET:
                connection: HTTPConnection = HTTPConnection(scope)
                if self._is_same_origin(connection) and self._has_cookie(connection):
                    await self._app(scope, receive, send)
                else:
                    await WebSocketClose(code=WS_1008_POLICY_VIOLATION)(scope, receive, send)

    def _http_answer(self, connection: HTTPConnection, method: str) -> ASGIApp:
        """Return what answers a request: the application, a redirect keeping the token, or a refusal."""
        if method not in self.SAFE_METHODS and not self._is_same_origin(connection):
            return PlainTextResponse(self.CROSS_ORIGIN_MESSAGE, status_code=HTTPStatus.FORBIDDEN)
        if self._is_token(connection.query_params.get(self.TOKEN_PARAMETER)):
            return self._remember_token(connection.url)
        if self._has_cookie(connection):
            return self._app
        return PlainTextResponse(self._forbidden_message, status_code=HTTPStatus.FORBIDDEN)

    def _has_cookie(self, connection: HTTPConnection) -> bool:
        return self._is_token(connection.cookies.get(self._cookie_name))

    def _is_token(self, presented: str | None) -> bool:
        return presented is not None and secrets.compare_digest(presented.encode(), self._token.encode())

    @staticmethod
    def _is_same_origin(connection: HTTPConnection) -> bool:
        origin: str | None = connection.headers.get("origin")
        if origin is None:
            return True
        return urlsplit(origin).netloc.lower() == connection.headers.get("host", "").lower()

    def _remember_token(self, url: URL) -> RedirectResponse:
        target: URL = url.remove_query_params(self.TOKEN_PARAMETER)
        location: str = target.path + (f"?{target.query}" if target.query else "")
        response: RedirectResponse = RedirectResponse(location, status_code=HTTPStatus.SEE_OTHER)
        response.set_cookie(self._cookie_name, self._token, httponly=True, samesite="lax")
        return response
