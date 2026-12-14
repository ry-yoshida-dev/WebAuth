"""Signing in with Slack."""

import httpx2

from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class SlackOAuthProvider(StandardOAuthProvider):
    """Signing in with Slack.

    Parameters
    ----------
    client_id : str
        Client ID from the Slack app settings.
    client_secret : str
        Client secret from the Slack app settings.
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
                provider_id="slack",
                name="Slack",
                authorization_endpoint="https://slack.com/openid/connect/authorize",
                token_endpoint="https://slack.com/api/openid.connect.token",
                user_endpoint="https://slack.com/api/openid.connect.userInfo",
                scopes=("openid", "profile", "email"),
                is_pkce_supported=False,
            ),
            client_id,
            client_secret,
            transport,
        )
