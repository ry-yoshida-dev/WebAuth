"""Signing in with LINE."""

import httpx2

from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class LineOAuthProvider(StandardOAuthProvider):
    """Signing in with LINE.

    LINE gives email addresses only to channels that applied for them, so users type theirs.

    Parameters
    ----------
    client_id : str
        Channel ID of the LINE Login channel.
    client_secret : str
        Channel secret of the LINE Login channel.
    transport : httpx2.BaseTransport | None
        Transport replacing the default one, for a proxy or for tests.
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        transport: httpx2.BaseTransport | None = None,
    ) -> None:
        super().__init__(
            OAuthProviderDefinition(
                provider_id="line",
                name="LINE",
                authorization_endpoint="https://access.line.me/oauth2/v2.1/authorize",
                token_endpoint="https://api.line.me/oauth2/v2.1/token",
                user_endpoint="https://api.line.me/oauth2/v2.1/userinfo",
                scopes=("openid", "profile"),
            ),
            client_id,
            client_secret,
            transport,
        )
