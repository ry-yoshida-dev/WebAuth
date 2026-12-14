"""Checking and hashing of passwords."""

import unicodedata

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

from ..auth_error import AuthError
from ..auth_error_code import AuthErrorCode
from .secret import new_secret


class PasswordHashing:
    """Checks and hashes passwords with Argon2id.

    Parameters
    ----------
    min_length : int
        Fewest characters of a new password.
    max_length : int
        Most characters of a password.
    """

    def __init__(self, min_length: int, max_length: int) -> None:
        self._min_length: int = min_length
        self._max_length: int = max_length
        self._hasher: PasswordHasher = PasswordHasher()
        self._unused_hash: str = self._hasher.hash(new_secret())

    def hash(self, password: str) -> str:
        """Hash a new password.

        Parameters
        ----------
        password : str
            The password.

        Returns
        -------
        str
            The hash.

        Raises
        ------
        AuthError
            If the password is too short or too long.
        """
        if not self._min_length <= len(password) <= self._max_length:
            raise AuthError(AuthErrorCode.INVALID_PASSWORD_LENGTH)
        return self._hasher.hash(self._normalize(password))

    def matches(self, password: str, password_hash: str | None) -> bool:
        """Whether a password is the one hashed.

        Takes as long when there is no hash, so that the time does not reveal whether an account exists.

        Parameters
        ----------
        password : str
            The password entered.
        password_hash : str | None
            Hash to compare with, or None when there is none.

        Returns
        -------
        bool
            True when they match.
        """
        if len(password) > self._max_length:
            return False
        try:
            is_match: bool = self._hasher.verify(password_hash or self._unused_hash, self._normalize(password))
        except VerificationError:
            return False
        return is_match and password_hash is not None

    @staticmethod
    def _normalize(password: str) -> str:
        # Keyboards and operating systems encode the same characters differently.
        return unicodedata.normalize("NFKC", password)
