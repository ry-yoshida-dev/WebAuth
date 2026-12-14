"""Reasons a request is refused, as sent to the browser."""

from enum import Enum


class AuthErrorCode(Enum):
    """Reason a request is refused; the browser turns it into text."""

    INVALID_CREDENTIALS = "invalid_credentials"
    INVALID_EMAIL = "invalid_email"
    INVALID_PASSWORD_LENGTH = "invalid_password_length"
    INVALID_CODE = "invalid_code"
    PENDING_EXPIRED = "pending_expired"
    RESET_EXPIRED = "reset_expired"
    RATE_LIMITED = "rate_limited"
    NOT_SIGNED_IN = "not_signed_in"
    FORBIDDEN_ORIGIN = "forbidden_origin"
    EMAIL_FAILED = "email_failed"
    UNKNOWN_PROVIDER = "unknown_provider"
    PROVIDER_CANCELLED = "provider_cancelled"
    PROVIDER_FAILED = "provider_failed"
    PROVIDER_ALREADY_LINKED = "provider_already_linked"
    IDENTITY_TAKEN = "identity_taken"
    LAST_SIGN_IN_METHOD = "last_sign_in_method"

    @property
    def http_status(self) -> int:
        """HTTP status code the reason is sent with."""
        match self:
            case AuthErrorCode.INVALID_CREDENTIALS | AuthErrorCode.NOT_SIGNED_IN:
                return 401
            case AuthErrorCode.FORBIDDEN_ORIGIN:
                return 403
            case AuthErrorCode.UNKNOWN_PROVIDER:
                return 404
            case (
                AuthErrorCode.PROVIDER_ALREADY_LINKED | AuthErrorCode.IDENTITY_TAKEN | AuthErrorCode.LAST_SIGN_IN_METHOD
            ):
                return 409
            case AuthErrorCode.RATE_LIMITED:
                return 429
            case AuthErrorCode.PROVIDER_FAILED | AuthErrorCode.EMAIL_FAILED:
                return 502
            case _:
                return 400
