"""Signing in with Google."""

from dataclasses import replace
from typing import override

import httpx2
from pydantic import JsonValue

from ..models import ProviderProfile
from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class GoogleOAuthProvider(StandardOAuthProvider):
    """Signing in with Google.

    Parameters
    ----------
    client_id : str
        Client ID from the Google Cloud console.
    client_secret : str
        Client secret from the Google Cloud console.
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
                provider_id="google",
                name="Google",
                authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
                token_endpoint="https://oauth2.googleapis.com/token",
                user_endpoint="https://openidconnect.googleapis.com/v1/userinfo",
                scopes=("openid", "email"),
                label_path=("email",),
                is_email_trusted=True,
            ),
            client_id,
            client_secret,
            transport,
        )

    @override
    def parse_profile(self, answer: JsonValue) -> ProviderProfile:
        profile: ProviderProfile = super().parse_profile(answer)
        # Google runs the mailbox only for Gmail and Workspace, whose users have an "hd" claim; another address may have
        # changed hands since Google verified it.
        is_workspace: bool = isinstance(answer, dict) and answer.get("hd") is not None
        is_google_mailbox: bool = is_workspace or (profile.email or "").lower().endswith("@gmail.com")
        return replace(profile, is_email_verified=profile.is_email_verified and is_google_mailbox)
