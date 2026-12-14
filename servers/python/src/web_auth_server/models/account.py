"""Registered user."""

from dataclasses import dataclass

from .identity import Identity


@dataclass(frozen=True)
class Account:
    """Registered user, whose email address has been confirmed.

    Parameters
    ----------
    account_id : str
        Identifier of the user, which never changes.
    email : str
        Email address, in lower case.
    password_hash : str | None
        Hash of the password, or None when the user only signs in through providers.
    identities : tuple[Identity, ...]
        External accounts the user signs in with.
    """

    account_id: str
    email: str
    password_hash: str | None
    identities: tuple[Identity, ...]

    def has_provider(self, provider_id: str) -> bool:
        """Whether an external account of a provider is linked.

        Parameters
        ----------
        provider_id : str
            Identifier of the provider.

        Returns
        -------
        bool
            True when one is linked.
        """
        return any(identity.provider_id == provider_id for identity in self.identities)
