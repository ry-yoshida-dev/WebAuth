"""Error raised when a request is refused."""

from .auth_error_code import AuthErrorCode


class AuthError(Exception):
    """A refused request.

    Parameters
    ----------
    code : AuthErrorCode
        Reason sent to the browser.
    """

    def __init__(self, code: AuthErrorCode) -> None:
        super().__init__(code.value)
        self.code: AuthErrorCode = code
