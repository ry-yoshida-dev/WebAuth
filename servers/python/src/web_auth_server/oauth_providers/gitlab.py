"""Signing in with GitLab."""

import httpx2

from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class GitLabOAuthProvider(StandardOAuthProvider):
    """Signing in with GitLab.

    Parameters
    ----------
    client_id : str
        Application ID from the GitLab settings.
    client_secret : str
        Secret from the GitLab settings.
    base_url : str
        Address of the GitLab server, without a slash at the end.
    transport : httpx2.BaseTransport | None
        Transport replacing the default one, for a proxy or for tests.
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        base_url: str = "https://gitlab.com",
        transport: httpx2.BaseTransport | None = None,
    ) -> None:
        super().__init__(
            OAuthProviderDefinition(
                provider_id="gitlab",
                name="GitLab",
                authorization_endpoint=f"{base_url}/oauth/authorize",
                token_endpoint=f"{base_url}/oauth/token",
                user_endpoint=f"{base_url}/oauth/userinfo",
                scopes=("openid", "profile", "email"),
                label_path=("nickname",),
                is_email_trusted=True,
            ),
            client_id,
            client_secret,
            transport,
        )
