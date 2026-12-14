"""What has to be known about an external service to sign in with it."""

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from urllib.parse import urlsplit

_ID_PATTERN: re.Pattern[str] = re.compile(r"[a-z0-9]+(?:[_-][a-z0-9]+)*")


@dataclass(frozen=True)
class OAuthProviderDefinition:
    """What has to be known about an external service to sign in with it.

    The paths tell where the service's answer about the user holds each value: ``("data", "id")`` reads ``id`` inside
    ``data``. Their defaults are the names of OpenID Connect.

    Parameters
    ----------
    provider_id : str
        Identifier used in addresses and stored with users. Never change it once in use.
    name : str
        Name shown to users.
    authorization_endpoint : str
        Address of the page asking the user for permission.
    token_endpoint : str
        Address exchanging a code for an access token.
    user_endpoint : str
        Address answering with the user as JSON.
    scopes : tuple[str, ...]
        Permissions asked for.
    subject_path : tuple[str, ...]
        Where the identifier of the user is. It must never change or be given to someone else, unlike handles.
    label_path : tuple[str, ...]
        Where the name shown to the user is; the email address is used when it is missing.
    email_path : tuple[str, ...]
        Where the email address is.
    email_verified_path : tuple[str, ...]
        Where the flag telling whether the address is verified is.
    is_email_trusted : bool
        Whether to register users without sending a code when the flag is set. Only for services that verify addresses
        themselves.
    is_pkce_supported : bool
        Whether the service supports PKCE with S256.
    is_basic_authentication : bool
        Whether the secret goes in the ``Authorization`` header instead of the form.
    authorization_query : Mapping[str, str]
        Parameters added to the address of the page, such as ``{"prompt": "select_account"}``.
    user_query : Mapping[str, str]
        Parameters added to ``user_endpoint``.
    """

    provider_id: str
    name: str
    authorization_endpoint: str
    token_endpoint: str
    user_endpoint: str
    scopes: tuple[str, ...]
    subject_path: tuple[str, ...] = ("sub",)
    label_path: tuple[str, ...] = ("name",)
    email_path: tuple[str, ...] = ("email",)
    email_verified_path: tuple[str, ...] = ("email_verified",)
    is_email_trusted: bool = False
    is_pkce_supported: bool = True
    is_basic_authentication: bool = False
    authorization_query: Mapping[str, str] = field(default_factory=dict[str, str])
    user_query: Mapping[str, str] = field(default_factory=dict[str, str])

    def __post_init__(self) -> None:
        """Validate the definition."""
        if _ID_PATTERN.fullmatch(self.provider_id) is None:
            raise ValueError("provider_id must consist of lower case letters, digits, hyphens and underscores")
        if not self.name:
            raise ValueError("name must not be empty")
        for endpoint in (self.authorization_endpoint, self.token_endpoint, self.user_endpoint):
            if urlsplit(endpoint).scheme != "https":
                raise ValueError(f"endpoints must use https: {endpoint}")
