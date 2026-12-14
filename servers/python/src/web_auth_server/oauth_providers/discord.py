"""Signing in with Discord."""

import httpx2

from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class DiscordOAuthProvider(StandardOAuthProvider):
    """Signing in with Discord.

    Parameters
    ----------
    client_id : str
        Client ID from the Discord developer portal.
    client_secret : str
        Client secret from the Discord developer portal.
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
                provider_id="discord",
                name="Discord",
                authorization_endpoint="https://discord.com/oauth2/authorize",
                token_endpoint="https://discord.com/api/oauth2/token",
                user_endpoint="https://discord.com/api/v10/users/@me",
                scopes=("identify", "email"),
                subject_path=("id",),
                label_path=("username",),
                email_verified_path=("verified",),
                is_email_trusted=True,
            ),
            client_id,
            client_secret,
            transport,
        )
