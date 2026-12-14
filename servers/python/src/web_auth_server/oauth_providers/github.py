"""Signing in with GitHub."""

from dataclasses import replace
from typing import override

import httpx2
from pydantic import BaseModel, TypeAdapter, ValidationError

from ..models import ProviderProfile
from ..oauth_provider_definition import OAuthProviderDefinition
from ..provider_error import ProviderError
from ..standard_oauth_provider import StandardOAuthProvider

_EMAILS_ENDPOINT: str = "https://api.github.com/user/emails"


class _GitHubEmail(BaseModel):
    email: str
    primary: bool
    verified: bool


_EMAILS: TypeAdapter[list[_GitHubEmail]] = TypeAdapter(list[_GitHubEmail])


class GitHubOAuthProvider(StandardOAuthProvider):
    """Signing in with GitHub.

    Parameters
    ----------
    client_id : str
        Client ID of the GitHub OAuth app.
    client_secret : str
        Client secret of the GitHub OAuth app.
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
                provider_id="github",
                name="GitHub",
                authorization_endpoint="https://github.com/login/oauth/authorize",
                token_endpoint="https://github.com/login/oauth/access_token",
                user_endpoint="https://api.github.com/user",
                scopes=("read:user", "user:email"),
                subject_path=("id",),
                label_path=("login",),
            ),
            client_id,
            client_secret,
            transport,
        )

    @override
    def read_profile(self, access_token: str) -> ProviderProfile:
        profile: ProviderProfile = super().read_profile(access_token)
        # The user itself only holds the address shown in public, without telling whether it is verified.
        try:
            emails: list[_GitHubEmail] = _EMAILS.validate_python(self.client.read(_EMAILS_ENDPOINT, access_token))
        except ValidationError:
            raise ProviderError("github: unexpected list of email addresses") from None
        primary: _GitHubEmail | None = next((email for email in emails if email.primary), None)
        if primary is None:
            return replace(profile, email=None, is_email_verified=False)
        return replace(profile, email=primary.email, is_email_verified=primary.verified)
