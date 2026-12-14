"""Signing in with X."""

from dataclasses import replace
from typing import override

import httpx2
from pydantic import JsonValue

from ..models import ProviderProfile
from ..oauth_provider_definition import OAuthProviderDefinition
from ..standard_oauth_provider import StandardOAuthProvider


class XOAuthProvider(StandardOAuthProvider):
    """Signing in with X.

    Parameters
    ----------
    client_id : str
        OAuth 2.0 client ID from the X developer console.
    client_secret : str
        OAuth 2.0 client secret from the X developer console.
    is_email_requested : bool
        Whether to ask for the email address, which the application's settings at X must allow. When False, users type
        theirs.
    transport : httpx2.BaseTransport | None
        Transport replacing the default one, for a proxy or for tests.
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        is_email_requested: bool = True,
        transport: httpx2.BaseTransport | None = None,
    ) -> None:
        super().__init__(
            OAuthProviderDefinition(
                provider_id="x",
                name="X",
                authorization_endpoint="https://x.com/i/oauth2/authorize",
                token_endpoint="https://api.x.com/2/oauth2/token",
                user_endpoint="https://api.x.com/2/users/me",
                # X requires tweet.read for reading the user, even though no posts are read.
                scopes=("users.read", "tweet.read", *(("users.email",) if is_email_requested else ())),
                subject_path=("data", "id"),
                label_path=("data", "username"),
                email_path=("data", "confirmed_email"),
                is_basic_authentication=True,
                user_query={"user.fields": "confirmed_email"} if is_email_requested else {},
            ),
            client_id,
            client_secret,
            transport,
        )

    @override
    def parse_profile(self, answer: JsonValue) -> ProviderProfile:
        profile: ProviderProfile = super().parse_profile(answer)
        # X has no flag: it only ever gives an address the user confirmed.
        return replace(profile, is_email_verified=profile.email is not None)
