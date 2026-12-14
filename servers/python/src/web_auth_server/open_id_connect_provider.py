"""External service found by its OpenID Connect address."""

from typing import override

import httpx2
from pydantic import BaseModel, ValidationError

from .models import ProviderProfile
from .oauth_provider import OAuthProvider
from .oauth_provider_definition import OAuthProviderDefinition
from .provider_error import ProviderError
from .standard_oauth_provider import StandardOAuthProvider


class _Discovery(BaseModel):
    issuer: str
    authorization_endpoint: str
    token_endpoint: str
    userinfo_endpoint: str
    token_endpoint_auth_methods_supported: tuple[str, ...] = ("client_secret_basic",)
    code_challenge_methods_supported: tuple[str, ...] = ()


class OpenIdConnectProvider(OAuthProvider):
    """Any service supporting OpenID Connect, such as Keycloak, Auth0 or Okta, found by its address.

    The endpoints are read from the service the first time a user signs in with it.

    Parameters
    ----------
    provider_id : str
        Identifier used in addresses and stored with users. Never change it once in use.
    name : str
        Name shown to users.
    issuer : str
        Address of the service, under which ``/.well-known/openid-configuration`` is found.
    client_id : str
        Identifier of the application at the service.
    client_secret : str
        Secret of the application at the service.
    scopes : tuple[str, ...]
        Permissions asked for.
    is_email_trusted : bool
        Whether to register users without sending a code when the service says the address is verified.
    timeout_seconds : float
        Time allowed for reading the endpoints.
    transport : httpx2.BaseTransport | None
        Transport replacing the default one, for a proxy or for tests.
    """

    def __init__(
        self,
        provider_id: str,
        name: str,
        issuer: str,
        client_id: str,
        client_secret: str,
        scopes: tuple[str, ...] = ("openid", "profile", "email"),
        is_email_trusted: bool = False,
        timeout_seconds: float = 10.0,
        transport: httpx2.BaseTransport | None = None,
    ) -> None:
        if not issuer.startswith("https://"):
            raise ValueError("issuer must use https")
        self._provider_id: str = provider_id
        self._name: str = name
        self._issuer: str = issuer
        self._client_id: str = client_id
        self._client_secret: str = client_secret
        self._scopes: tuple[str, ...] = scopes
        self._is_email_trusted: bool = is_email_trusted
        self._timeout_seconds: float = timeout_seconds
        self._transport: httpx2.BaseTransport | None = transport
        self._discovered: StandardOAuthProvider | None = None

    @property
    @override
    def provider_id(self) -> str:
        return self._provider_id

    @property
    @override
    def name(self) -> str:
        return self._name

    @override
    def authorization_url(self, state: str, code_challenge: str, redirect_uri: str) -> str:
        return self._discover().authorization_url(state, code_challenge, redirect_uri)

    @override
    def fetch_profile(self, code: str, code_verifier: str, redirect_uri: str) -> ProviderProfile:
        return self._discover().fetch_profile(code, code_verifier, redirect_uri)

    def _discover(self) -> StandardOAuthProvider:
        # Two threads may both read the endpoints at first; they reach the same result, so no lock is needed.
        if self._discovered is None:
            self._discovered = self._read_endpoints()
        return self._discovered

    def _read_endpoints(self) -> StandardOAuthProvider:
        try:
            with httpx2.Client(timeout=self._timeout_seconds, transport=self._transport) as client:
                response: httpx2.Response = client.get(f"{self._issuer.rstrip('/')}/.well-known/openid-configuration")
                response.raise_for_status()
            found: _Discovery = _Discovery.model_validate_json(response.content)
            if found.issuer != self._issuer:
                raise ProviderError(f"{self._provider_id}: the service calls itself {found.issuer}")
            definition: OAuthProviderDefinition = OAuthProviderDefinition(
                provider_id=self._provider_id,
                name=self._name,
                authorization_endpoint=found.authorization_endpoint,
                token_endpoint=found.token_endpoint,
                user_endpoint=found.userinfo_endpoint,
                scopes=self._scopes,
                is_email_trusted=self._is_email_trusted,
                is_pkce_supported="S256" in found.code_challenge_methods_supported,
                is_basic_authentication="client_secret_post" not in found.token_endpoint_auth_methods_supported,
            )
        except (httpx2.HTTPError, ValidationError, ValueError) as error:
            raise ProviderError(f"{self._provider_id}: the endpoints could not be read") from error
        return StandardOAuthProvider(definition, self._client_id, self._client_secret, self._transport)
