"""What a provider tells about a user."""

from dataclasses import dataclass

from .identity import Identity


@dataclass(frozen=True)
class ProviderProfile:
    """What a provider tells about a user.

    Parameters
    ----------
    identity : Identity
        The user's account at the provider.
    email : str | None
        Email address, or None when the provider gives none.
    is_email_verified : bool
        Whether the provider vouches that the address belongs to the user. When False, the user confirms it with a code.
    """

    identity: Identity
    email: str | None
    is_email_verified: bool
