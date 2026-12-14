"""Serve the sign-in routes for the demo page, on this computer only.

Every service is a stand-in unless its credentials are set: with ``GOOGLE_CLIENT_ID`` and ``GOOGLE_CLIENT_SECRET``, for
example, the Google button uses the real Google. Accounts are kept in memory and forgotten when the server stops.
"""

import argparse
import os
from collections.abc import Callable

import uvicorn
from demo_outbox import DemoOutbox
from demo_pages import DemoPages
from demo_provider import DemoProvider
from fastapi import FastAPI

from web_auth_server import (
    AuthSettings,
    DiscordOAuthProvider,
    FacebookOAuthProvider,
    GitHubOAuthProvider,
    GitLabOAuthProvider,
    GoogleOAuthProvider,
    LineOAuthProvider,
    LinkedInOAuthProvider,
    MicrosoftOAuthProvider,
    OAuthProvider,
    SlackOAuthProvider,
    WebAuth,
    XOAuthProvider,
    YahooJapanOAuthProvider,
)

# Shown even without credentials, as stand-ins.
_STAND_INS: dict[str, str] = {"google": "Google", "x": "X", "facebook": "Facebook"}
_PROVIDERS: dict[str, Callable[[str, str], OAuthProvider]] = {
    "google": GoogleOAuthProvider,
    "x": XOAuthProvider,
    "facebook": FacebookOAuthProvider,
    "github": GitHubOAuthProvider,
    "microsoft": MicrosoftOAuthProvider,
    "line": LineOAuthProvider,
    "yahoo_japan": YahooJapanOAuthProvider,
    "discord": DiscordOAuthProvider,
    "gitlab": GitLabOAuthProvider,
    "slack": SlackOAuthProvider,
    "linkedin": LinkedInOAuthProvider,
}


def _choose_providers() -> list[OAuthProvider]:
    chosen: list[OAuthProvider] = []
    for provider_id, create in _PROVIDERS.items():
        client_id: str = os.environ.get(f"{provider_id.upper()}_CLIENT_ID", "")
        client_secret: str = os.environ.get(f"{provider_id.upper()}_CLIENT_SECRET", "")
        if client_id and client_secret:
            chosen.append(create(client_id, client_secret))
        elif provider_id in _STAND_INS:
            chosen.append(DemoProvider(provider_id, _STAND_INS[provider_id]))
    return chosen


def build_app(app_url: str) -> FastAPI:
    """Build the demo application.

    Parameters
    ----------
    app_url : str
        Address of the demo page.

    Returns
    -------
    FastAPI
        The application.
    """
    settings: AuthSettings = AuthSettings(app_url=app_url, app_name="YourApp")
    outbox: DemoOutbox = DemoOutbox()
    providers: list[OAuthProvider] = _choose_providers()
    app: FastAPI = FastAPI()
    WebAuth.with_sqlite(settings, outbox, None, providers).install(app)
    stand_ins: list[DemoProvider] = [provider for provider in providers if isinstance(provider, DemoProvider)]
    app.include_router(DemoPages(settings, stand_ins, outbox).build_router())
    return app


if __name__ == "__main__":
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app-url", default="http://localhost:5173/", help="address of the demo page")
    parser.add_argument("--port", type=int, default=8767, help="port to serve on")
    arguments: argparse.Namespace = parser.parse_args()
    uvicorn.run(build_app(arguments.app_url), host="127.0.0.1", port=arguments.port)
