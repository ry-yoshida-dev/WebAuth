"""Random secrets and the hashes they are stored as."""

import hashlib
import secrets


def new_secret() -> str:
    """Create a secret no one can guess.

    Returns
    -------
    str
        The secret, safe in addresses and cookies.
    """
    return secrets.token_urlsafe(32)


def hash_secret(secret: str) -> str:
    """Hash a secret for storage, so that a leaked database holds nothing usable.

    Only for secrets too long to guess; passwords need ``PasswordHashing``.

    Parameters
    ----------
    secret : str
        The secret.

    Returns
    -------
    str
        The hash.
    """
    return hashlib.sha256(secret.encode()).hexdigest()
