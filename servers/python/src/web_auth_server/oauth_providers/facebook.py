"""Signing in with Facebook."""

import hashlib
import hmac
from typing import override

import httpx2

from ..models import ProviderProfile
from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class FacebookOAuthProvider(StandardOAuthProvider):
    """Signing in with Facebook.

    Facebook does not tell whether an address is verified, so users confirm theirs with a code.

    Parameters
    ----------
    client_id : str
        App ID from the Meta app dashboard.
    client_secret : str
        App secret from the Meta app dashboard.
    graph_version : str
        Version of the Graph API; Meta withdraws each one some years after its release.
    transport : httpx2.BaseTransport | None
        Transport replacing the default one, for a proxy or for tests.
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        graph_version: str = "v27.0",
        transport: httpx2.BaseTransport | None = None,
    ) -> None:
        super().__init__(
            OAuthProviderDefinition(
                provider_id="facebook",
                name="Facebook",
                authorization_endpoint=f"https://www.facebook.com/{graph_version}/dialog/oauth",
                token_endpoint=f"https://graph.facebook.com/{graph_version}/oauth/access_token",
                user_endpoint=f"https://graph.facebook.com/{graph_version}/me",
                scopes=("public_profile", "email"),
                subject_path=("id",),
                is_pkce_supported=False,
                user_query={"fields": "id,name,email"},
            ),
            client_id,
            client_secret,
            transport,
        )
        self._client_secret: str = client_secret

    @override
    def read_profile(self, access_token: str) -> ProviderProfile:
        # Lets the app require proof that a request comes from its own server, not from whoever obtained a token.
        proof: str = hmac.new(self._client_secret.encode(), access_token.encode(), hashlib.sha256).hexdigest()
        query: dict[str, str] = {**self.definition.user_query, "appsecret_proof": proof}
        return self.parse_profile(self.client.read(self.definition.user_endpoint, access_token, query))
