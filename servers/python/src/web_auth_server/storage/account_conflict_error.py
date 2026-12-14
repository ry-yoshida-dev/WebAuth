"""Error raised when an email address or an external account is in use."""


class AccountConflictError(Exception):
    """The email address or the external account is in use already."""
