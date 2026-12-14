"""External service users can sign in with."""

from abc import ABC, abstractmethod

from .models import ProviderProfile


class OAuthProvider(ABC):
    """External service users can sign in with, through the OAuth 2.0 authorization code flow."""

    @property
    @abstractmethod
    def provider_id(self) -> str:
        """Identifier used in addresses and stored with users, such as ``google``. Never change it once in use."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Name shown to users."""

    @abstractmethod
    def authorization_url(self, state: str, code_challenge: str, redirect_uri: str) -> str:
        """Build the address of the provider's page asking the user for permission.

        Parameters
        ----------
        state : str
            Value the provider returns unchanged.
        code_challenge : str
            S256 PKCE challenge, left out by providers that do not support PKCE.
        redirect_uri : str
            Address the provider sends the browser back to.

        Returns
        -------
        str
            The address.

        Raises
        ------
        ProviderError
            If the provider is needed to build it and does not answer as expected.
        """

    @abstractmethod
    def fetch_profile(self, code: str, code_verifier: str, redirect_uri: str) -> ProviderProfile:
        """Exchange the returned code for what the provider tells about the user.

        Parameters
        ----------
        code : str
            Code the provider returned through the browser.
        code_verifier : str
            PKCE secret the challenge was made from.
        redirect_uri : str
            Address given to ``authorization_url``.

        Returns
        -------
        ProviderProfile
            The user at the provider.

        Raises
        ------
        ProviderError
            If the provider refuses the code or answers unexpectedly.
        """
