"""Signing in with email and with external accounts, for FastAPI applications."""

from .access_guard import AccessGuard
from .auth_error import AuthError
from .auth_error_code import AuthErrorCode
from .auth_settings import AuthSettings
from .authorization_code_client import AuthorizationCodeClient
from .email_delivery_error import EmailDeliveryError
from .email_sender import EmailSender
from .email_senders import ConsoleEmailSender, SmtpEmailSender
from .models import Account, Identity, ProviderProfile
from .oauth_provider import OAuthProvider
from .oauth_provider_definition import OAuthProviderDefinition
from .oauth_providers import (
    DiscordOAuthProvider,
    FacebookOAuthProvider,
    GitHubOAuthProvider,
    GitLabOAuthProvider,
    GoogleOAuthProvider,
    LineOAuthProvider,
    LinkedInOAuthProvider,
    MicrosoftOAuthProvider,
    SlackOAuthProvider,
    XOAuthProvider,
    YahooJapanOAuthProvider,
)
from .open_id_connect_provider import OpenIdConnectProvider
from .provider_error import ProviderError
from .rate_limit import RateLimit
from .standard_oauth_provider import StandardOAuthProvider
from .storage import (
    AccountConflictError,
    AccountStore,
    ExpiringStore,
    SqliteAccountStore,
    SqliteDatabase,
    SqliteExpiringStore,
)
from .web_auth import WebAuth

__all__ = [
    "AccessGuard",
    "Account",
    "AccountConflictError",
    "AccountStore",
    "AuthError",
    "AuthErrorCode",
    "AuthSettings",
    "AuthorizationCodeClient",
    "ConsoleEmailSender",
    "DiscordOAuthProvider",
    "EmailDeliveryError",
    "EmailSender",
    "ExpiringStore",
    "FacebookOAuthProvider",
    "GitHubOAuthProvider",
    "GitLabOAuthProvider",
    "GoogleOAuthProvider",
    "Identity",
    "LineOAuthProvider",
    "LinkedInOAuthProvider",
    "MicrosoftOAuthProvider",
    "OAuthProvider",
    "OAuthProviderDefinition",
    "OpenIdConnectProvider",
    "ProviderError",
    "ProviderProfile",
    "RateLimit",
    "SlackOAuthProvider",
    "SmtpEmailSender",
    "SqliteAccountStore",
    "SqliteDatabase",
    "SqliteExpiringStore",
    "StandardOAuthProvider",
    "WebAuth",
    "XOAuthProvider",
    "YahooJapanOAuthProvider",
]
