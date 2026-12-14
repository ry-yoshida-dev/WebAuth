"""HTTP side of the OAuth 2.0 authorization code flow."""

from collections.abc import Mapping
from urllib.parse import urlencode

import httpx2
from pydantic import BaseModel, JsonValue, TypeAdapter, ValidationError

from .oauth_provider_definition import OAuthProviderDefinition
from .provider_error import ProviderError


class _TokenAnswer(BaseModel):
    access_token: str


_JSON: TypeAdapter[JsonValue] = TypeAdapter(JsonValue)


class AuthorizationCodeClient:
    """HTTP side of the OAuth 2.0 authorization code flow.

    Parameters
    ----------
    definition : OAuthProviderDefinition
        The external service.
    client_id : str
        Identifier of the application at the service.
    client_secret : str
        Secret of the application at the service.
    timeout_seconds : float
        Time allowed for each request.
    transport : httpx2.BaseTransport | None
        Transport replacing the default one, for a proxy or for tests.
    """

    def __init__(
        self,
        definition: OAuthProviderDefinition,
        client_id: str,
        client_secret: str,
        timeout_seconds: float = 10.0,
        transport: httpx2.BaseTransport | None = None,
    ) -> None:
        if not client_id or not client_secret:
            raise ValueError("client_id and client_secret must not be empty")
        self._definition: OAuthProviderDefinition = definition
        self._client_id: str = client_id
        self._client_secret: str = client_secret
        self._http: httpx2.Client = httpx2.Client(timeout=timeout_seconds, transport=transport)

    def authorization_url(self, state: str, code_challenge: str, redirect_uri: str) -> str:
        """Build the address of the page asking the user for permission.

        Parameters
        ----------
        state : str
            Value the service returns unchanged.
        code_challenge : str
            S256 PKCE challenge.
        redirect_uri : str
            Address the service sends the browser back to.

        Returns
        -------
        str
            The address.
        """
        query: dict[str, str] = {
            **self._definition.authorization_query,
            "response_type": "code",
            "client_id": self._client_id,
            "redirect_uri": redirect_uri,
            "scope": " ".join(self._definition.scopes),
            "state": state,
        }
        if self._definition.is_pkce_supported:
            query |= {"code_challenge": code_challenge, "code_challenge_method": "S256"}
        return f"{self._definition.authorization_endpoint}?{urlencode(query)}"

    def exchange(self, code: str, code_verifier: str, redirect_uri: str) -> str:
        """Exchange a code for an access token.

        Parameters
        ----------
        code : str
            Code returned through the browser.
        code_verifier : str
            PKCE secret the challenge was made from.
        redirect_uri : str
            Address given to ``authorization_url``.

        Returns
        -------
        str
            The access token.

        Raises
        ------
        ProviderError
            If the service refuses the code or answers unexpectedly.
        """
        form: dict[str, str] = {"grant_type": "authorization_code", "code": code, "redirect_uri": redirect_uri}
        if self._definition.is_pkce_supported:
            form["code_verifier"] = code_verifier
        authentication: httpx2.BasicAuth | None = None
        if self._definition.is_basic_authentication:
            authentication = httpx2.BasicAuth(self._client_id, self._client_secret)
        else:
            form |= {"client_id": self._client_id, "client_secret": self._client_secret}
        request: httpx2.Request = self._http.build_request(
            "POST", self._definition.token_endpoint, data=form, headers={"Accept": "application/json"}
        )
        content: bytes = self._send(request, authentication)
        try:
            return _TokenAnswer.model_validate_json(content).access_token
        except ValidationError:
            # The cause is dropped, because its text quotes the answer, which may hold a token.
            raise ProviderError(f"{request.url.host}: no access token in the answer") from None

    def read(self, url: str, access_token: str, query: Mapping[str, str] | None = None) -> JsonValue:
        """Read from the service on behalf of the user.

        Parameters
        ----------
        url : str
            Address to read.
        access_token : str
            Access token of the user.
        query : Mapping[str, str] | None
            Query parameters.

        Returns
        -------
        JsonValue
            The answer.

        Raises
        ------
        ProviderError
            If the service refuses the request or does not answer with JSON.
        """
        headers: dict[str, str] = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}
        request: httpx2.Request = self._http.build_request("GET", url, params=dict(query or {}), headers=headers)
        content: bytes = self._send(request, None)
        try:
            return _JSON.validate_json(content)
        except ValidationError:
            raise ProviderError(f"{request.url.host}: the answer is not JSON") from None

    def _send(self, request: httpx2.Request, authentication: httpx2.BasicAuth | None) -> bytes:
        try:
            response: httpx2.Response = self._http.send(request, auth=authentication)
            response.raise_for_status()
        except httpx2.HTTPStatusError as error:
            raise ProviderError(f"{request.url.host}: status {error.response.status_code}") from error
        except httpx2.HTTPError as error:
            raise ProviderError(f"{request.url.host}: {type(error).__name__}") from error
        return response.content
