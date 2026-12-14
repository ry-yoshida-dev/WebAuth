"""External services ready to sign in with."""

from .discord import DiscordOAuthProvider
from .facebook import FacebookOAuthProvider
from .github import GitHubOAuthProvider
from .gitlab import GitLabOAuthProvider
from .google import GoogleOAuthProvider
from .line import LineOAuthProvider
from .linkedin import LinkedInOAuthProvider
from .microsoft import MicrosoftOAuthProvider
from .slack import SlackOAuthProvider
from .x import XOAuthProvider
from .yahoo_japan import YahooJapanOAuthProvider

__all__ = [
    "DiscordOAuthProvider",
    "FacebookOAuthProvider",
    "GitHubOAuthProvider",
    "GitLabOAuthProvider",
    "GoogleOAuthProvider",
    "LineOAuthProvider",
    "LinkedInOAuthProvider",
    "MicrosoftOAuthProvider",
    "SlackOAuthProvider",
    "XOAuthProvider",
    "YahooJapanOAuthProvider",
]
