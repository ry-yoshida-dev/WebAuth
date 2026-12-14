"""External service working from its definition alone."""

from typing import override

import httpx2
from pydantic import JsonValue

from .authorization_code_client import AuthorizationCodeClient
from .models import Identity, ProviderProfile
from .oauth_provider import OAuthProvider
from .oauth_provider_definition import OAuthProviderDefinition
from .provider_error import ProviderError


class StandardOAuthProvider(OAuthProvider):
    """External service working from its definition alone; enough for most services.

    A service whose answer needs more than reading values overrides ``read_profile``.

    Parameters
    ----------
    definition : OAuthProviderDefinition
        The service.
    client_id : str
        Identifier of the application at the service.
    client_secret : str
        Secret of the application at the service.
    transport : httpx2.BaseTransport | None
        Transport replacing the default one, for a proxy or for tests.
    """

    def __init__(
        self,
        definition: OAuthProviderDefinition,
        client_id: str,
        client_secret: str,
        transport: httpx2.BaseTransport | None = None,
    ) -> None:
        self.definition: OAuthProviderDefinition = definition
        self.client: AuthorizationCodeClient = AuthorizationCodeClient(
            definition, client_id, client_secret, transport=transport
        )

    @property
    @override
    def provider_id(self) -> str:
        return self.definition.provider_id

    @property
    @override
    def name(self) -> str:
        return self.definition.name

    @override
    def authorization_url(self, state: str, code_challenge: str, redirect_uri: str) -> str:
        return self.client.authorization_url(state, code_challenge, redirect_uri)

    @override
    def fetch_profile(self, code: str, code_verifier: str, redirect_uri: str) -> ProviderProfile:
        return self.read_profile(self.client.exchange(code, code_verifier, redirect_uri))

    def read_profile(self, access_token: str) -> ProviderProfile:
        """Ask the service about the user.

        Parameters
        ----------
        access_token : str
            Access token of the user.

        Returns
        -------
        ProviderProfile
            The user at the service.

        Raises
        ------
        ProviderError
            If the service refuses the request or answers unexpectedly.
        """
        return self.parse_profile(
            self.client.read(self.definition.user_endpoint, access_token, self.definition.user_query)
        )

    def parse_profile(self, answer: JsonValue) -> ProviderProfile:
        """Read the values the definition points at.

        Parameters
        ----------
        answer : JsonValue
            Answer of the service about the user.

        Returns
        -------
        ProviderProfile
            The user at the service.

        Raises
        ------
        ProviderError
            If the identifier of the user is missing.
        """
        subject: str | None = self._read_text(answer, self.definition.subject_path)
        if subject is None:
            raise ProviderError(f"{self.provider_id}: no user identifier in the answer")
        email: str | None = self._read_text(answer, self.definition.email_path)
        label: str = self._read_text(answer, self.definition.label_path) or email or self.name
        # Some services write the flag as text.
        is_flagged: bool = self._read(answer, self.definition.email_verified_path) in (True, "true")
        return ProviderProfile(
            identity=Identity(provider_id=self.provider_id, subject=subject, label=label),
            email=email,
            is_email_verified=self.definition.is_email_trusted and is_flagged,
        )

    @staticmethod
    def _read(answer: JsonValue, path: tuple[str, ...]) -> JsonValue:
        value: JsonValue = answer
        for key in path:
            if not isinstance(value, dict):
                return None
            value = value.get(key)
        return value

    @classmethod
    def _read_text(cls, answer: JsonValue, path: tuple[str, ...]) -> str | None:
        value: JsonValue = cls._read(answer, path)
        if isinstance(value, bool) or not isinstance(value, str | int):
            return None
        return str(value) or None
