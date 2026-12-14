"""Signing in with a password, and changing it."""

import logging
from datetime import UTC, datetime

from ..auth_error import AuthError
from ..auth_error_code import AuthErrorCode
from ..auth_settings import AuthSettings
from ..email_composer import EmailComposer
from ..email_delivery_error import EmailDeliveryError
from ..locale import Locale
from ..models import Account, BrowserTokens
from ..storage import AccountStore, ExpiringStore
from .email_address import parse_email
from .password_hashing import PasswordHashing
from .rate_limiter import RateLimiter
from .secret import hash_secret, new_secret
from .session_service import SessionService

_LOGGER: logging.Logger = logging.getLogger(__name__)


class PasswordService:
    """Signs users in with a password, and changes it.

    Parameters
    ----------
    settings : AuthSettings
        Settings of the routes.
    accounts : AccountStore
        Where users are kept.
    store : ExpiringStore
        Where reset links are kept.
    sessions : SessionService
        Starts and ends sign-ins.
    passwords : PasswordHashing
        Checks and hashes passwords.
    limiter : RateLimiter
        Limits emails and password entries.
    composer : EmailComposer
        Sends the emails.
    """

    def __init__(
        self,
        settings: AuthSettings,
        accounts: AccountStore,
        store: ExpiringStore,
        sessions: SessionService,
        passwords: PasswordHashing,
        limiter: RateLimiter,
        composer: EmailComposer,
    ) -> None:
        self._settings: AuthSettings = settings
        self._accounts: AccountStore = accounts
        self._store: ExpiringStore = store
        self._sessions: SessionService = sessions
        self._passwords: PasswordHashing = passwords
        self._limiter: RateLimiter = limiter
        self._composer: EmailComposer = composer

    def sign_in(self, email: str, password: str) -> BrowserTokens:
        """Sign in with a password.

        Parameters
        ----------
        email : str
            Email address as entered.
        password : str
            Password as entered.

        Returns
        -------
        BrowserTokens
            Tokens for the browser.
        """
        address: str = parse_email(email)
        self._limiter.count("sign_in", address, self._settings.sign_in_limit)
        account: Account | None = self._accounts.find_by_email(address)
        is_match: bool = self._passwords.matches(password, None if account is None else account.password_hash)
        if account is None or not is_match:
            raise AuthError(AuthErrorCode.INVALID_CREDENTIALS)
        self._limiter.reset("sign_in", address)
        return self._sessions.start(account.account_id)

    def check_reset_request(self, email: str) -> str:
        """Check a request for a reset link, before answering it.

        Parameters
        ----------
        email : str
            Email address as entered.

        Returns
        -------
        str
            The address to pass to ``send_reset_link``.
        """
        address: str = parse_email(email)
        self._limiter.count("email", address, self._settings.email_limit)
        return address

    def send_reset_link(self, email: str, locale: Locale) -> None:
        """Send a reset link if the address is registered.

        Meant to run after the request is answered, so that the time taken does not reveal whether it is.

        Parameters
        ----------
        email : str
            Address returned by ``check_reset_request``.
        locale : Locale
            Language of the email.
        """
        account: Account | None = self._accounts.find_by_email(email)
        if account is None:
            return
        token: str = new_secret()
        lifetime_minutes: int = int(self._settings.reset_lifetime.total_seconds() // 60)
        self._store.put(
            self._reset_key(token),
            account.account_id,
            datetime.now(UTC) + self._settings.reset_lifetime,
            self._reset_group(account.account_id),
        )
        # In the fragment, the token is not sent to the server of the page and stays out of its logs.
        link: str = f"{self._settings.app_url}#reset_token={token}"
        try:
            self._composer.send_reset_link(email, link, lifetime_minutes, locale)
        except EmailDeliveryError:
            _LOGGER.exception("A password reset link could not be sent")

    def reset(self, token: str, password: str) -> None:
        """Choose a new password with a reset link, signing the user out everywhere.

        Parameters
        ----------
        token : str
            Token of the link.
        password : str
            New password.
        """
        # Hashed first, so that a password refused for its length does not use up the link.
        password_hash: str = self._passwords.hash(password)
        account_id: str | None = self._store.take(self._reset_key(token))
        if account_id is None:
            raise AuthError(AuthErrorCode.RESET_EXPIRED)
        self._replace(account_id, password_hash)

    def change(self, tokens: BrowserTokens, current_password: str, new_password: str) -> BrowserTokens:
        """Change the password of the user signed in, signing out the other browsers.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.
        current_password : str
            Password so far.
        new_password : str
            New password.

        Returns
        -------
        BrowserTokens
            Tokens for the browser.
        """
        account: Account = self._sessions.require(tokens)
        self._limiter.count("sign_in", account.email, self._settings.sign_in_limit)
        if not self._passwords.matches(current_password, account.password_hash):
            raise AuthError(AuthErrorCode.INVALID_CREDENTIALS)
        self._limiter.reset("sign_in", account.email)
        self._replace(account.account_id, self._passwords.hash(new_password))
        return self._sessions.start(account.account_id)

    def _replace(self, account_id: str, password_hash: str) -> None:
        self._accounts.set_password(account_id, password_hash)
        self._sessions.end_all(account_id)
        self._store.delete_group(self._reset_group(account_id))

    @staticmethod
    def _reset_key(token: str) -> str:
        return f"reset:{hash_secret(token)}"

    @staticmethod
    def _reset_group(account_id: str) -> str:
        return f"resets:{account_id}"
