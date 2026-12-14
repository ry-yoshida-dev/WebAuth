"""Where registered users are kept."""

from abc import ABC, abstractmethod

from ..models import Account, Identity


class AccountStore(ABC):
    """Where registered users are kept. Methods are called from several threads at once."""

    @abstractmethod
    def create(self, email: str, password_hash: str | None, identity: Identity | None) -> Account:
        """Register a user.

        Parameters
        ----------
        email : str
            Confirmed email address, in lower case.
        password_hash : str | None
            Hash of the password, if any.
        identity : Identity | None
            External account, if any.

        Returns
        -------
        Account
            The user registered.

        Raises
        ------
        AccountConflictError
            If the email address or the external account belongs to a user already.
        """

    @abstractmethod
    def find(self, account_id: str) -> Account | None:
        """Find a user by identifier."""

    @abstractmethod
    def find_by_email(self, email: str) -> Account | None:
        """Find a user by email address, in lower case."""

    @abstractmethod
    def find_by_identity(self, provider_id: str, subject: str) -> Account | None:
        """Find the user an external account belongs to."""

    @abstractmethod
    def set_password(self, account_id: str, password_hash: str) -> None:
        """Replace the password hash of a user."""

    @abstractmethod
    def add_identity(self, account_id: str, identity: Identity) -> None:
        """Link an external account to a user.

        Raises
        ------
        AccountConflictError
            If the external account belongs to a user already, or the user has one of the same provider.
        """

    @abstractmethod
    def remove_identity(self, account_id: str, provider_id: str) -> bool:
        """Unlink an external account, unless the user could no longer sign in without it.

        The check and the removal must be one atomic operation.

        Returns
        -------
        bool
            False when it is the only way left to sign in, and was kept.
        """
