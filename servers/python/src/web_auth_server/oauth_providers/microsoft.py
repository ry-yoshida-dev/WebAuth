"""Signing in with Microsoft."""

import httpx2

from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class MicrosoftOAuthProvider(StandardOAuthProvider):
    """Signing in with Microsoft.

    An organization's administrator can write any email address on an account, so users confirm theirs with a code.

    Parameters
    ----------
    client_id : str
        Application ID from the Microsoft Entra admin center.
    client_secret : str
        Client secret from the Microsoft Entra admin center.
    tenant : str
        Who may sign in: ``common`` for everyone, ``consumers``, ``organizations``, or the ID of one organization.
    transport : httpx2.BaseTransport | None
        Transport replacing the default one, for a proxy or for tests.
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        tenant: str = "common",
        transport: httpx2.BaseTransport | None = None,
    ) -> None:
        super().__init__(
            OAuthProviderDefinition(
                provider_id="microsoft",
                name="Microsoft",
                authorization_endpoint=f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize",
                token_endpoint=f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",
                user_endpoint="https://graph.microsoft.com/oidc/userinfo",
                scopes=("openid", "profile", "email"),
            ),
            client_id,
            client_secret,
            transport,
        )
