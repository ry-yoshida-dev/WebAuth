"""Signing in with LinkedIn."""

import httpx2

from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class LinkedInOAuthProvider(StandardOAuthProvider):
    """Signing in with LinkedIn.

    Parameters
    ----------
    client_id : str
        Client ID from the LinkedIn developer portal.
    client_secret : str
        Client secret from the LinkedIn developer portal.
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
                provider_id="linkedin",
                name="LinkedIn",
                authorization_endpoint="https://www.linkedin.com/oauth/v2/authorization",
                token_endpoint="https://www.linkedin.com/oauth/v2/accessToken",
                user_endpoint="https://api.linkedin.com/v2/userinfo",
                scopes=("openid", "profile", "email"),
                is_email_trusted=True,
                is_pkce_supported=False,
            ),
            client_id,
            client_secret,
            transport,
        )
