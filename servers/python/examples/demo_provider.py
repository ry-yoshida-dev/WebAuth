"""External service made up for the demo."""

import hashlib
import secrets
from typing import override
from urllib.parse import urlencode

from web_auth_server import Identity, OAuthProvider, ProviderError, ProviderProfile


class DemoProvider(OAuthProvider):
    """External service made up for the demo, whose page is served by ``DemoPages``.

    Parameters
    ----------
    provider_id : str
        Identifier of the service it stands in for, which decides the icon of its button.
    name : str
        Name of the service it stands in for.
    """

    def __init__(self, provider_id: str, name: str) -> None:
        self._provider_id: str = provider_id
        self._name: str = name
        self._emails_by_code: dict[str, tuple[str, bool]] = {}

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
        return f"/demo/providers/{self._provider_id}?{urlencode({'state': state})}"

    @override
    def fetch_profile(self, code: str, code_verifier: str, redirect_uri: str) -> ProviderProfile:
        if code not in self._emails_by_code:
            raise ProviderError("demo: unknown code")
        email, is_email_shared = self._emails_by_code.pop(code)
        return ProviderProfile(
            identity=Identity(
                provider_id=self._provider_id, subject=hashlib.sha256(email.encode()).hexdigest(), label=email
            ),
            email=email if is_email_shared else None,
            is_email_verified=is_email_shared,
        )

    def allow(self, email: str, is_email_shared: bool) -> str:
        """Give permission as the user.

        Parameters
        ----------
        email : str
            Address standing for the user at the service.
        is_email_shared : bool
            Whether the service passes the address on.

        Returns
        -------
        str
            Code to return to the application.
        """
        code: str = secrets.token_urlsafe(16)
        self._emails_by_code[code] = (email, is_email_shared)
        return code
