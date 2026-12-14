"""Signing in with Yahoo! JAPAN."""

import httpx2

from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class YahooJapanOAuthProvider(StandardOAuthProvider):
    """Signing in with Yahoo! JAPAN.

    Parameters
    ----------
    client_id : str
        Client ID from the Yahoo! JAPAN developer network.
    client_secret : str
        Secret from the Yahoo! JAPAN developer network.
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
                provider_id="yahoo_japan",
                name="Yahoo! JAPAN",
                authorization_endpoint="https://auth.login.yahoo.co.jp/yconnect/v2/authorization",
                token_endpoint="https://auth.login.yahoo.co.jp/yconnect/v2/token",
                user_endpoint="https://userinfo.yahooapis.jp/yconnect/v2/attribute",
                scopes=("openid", "profile", "email"),
                label_path=("nickname",),
                is_basic_authentication=True,
            ),
            client_id,
            client_secret,
            transport,
        )
