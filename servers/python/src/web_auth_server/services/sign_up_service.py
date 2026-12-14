"""Sign-ups, from the first step to the registered user."""

import secrets
from datetime import UTC, datetime

from ..auth_error import AuthError
from ..auth_error_code import AuthErrorCode
from ..auth_settings import AuthSettings
from ..email_composer import EmailComposer
from ..email_delivery_error import EmailDeliveryError
from ..locale import Locale
from ..models import Account, BrowserTokens, Identity, PendingSignUp, PendingStep, ProviderProfile
from ..storage import AccountConflictError, AccountStore, ExpiringStore
from .email_address import is_email, parse_email
from .password_hashing import PasswordHashing
from .rate_limiter import RateLimiter
from .secret import hash_secret, new_secret
from .session_service import SessionService


class SignUpService:
    """Takes sign-ups from the first step to the registered user.

    A user is registered only once the email address is proven to be theirs, and an external account is linked to an
    existing user only once that user's password or mailbox is proven.

    Parameters
    ----------
    settings : AuthSettings
        Settings of the routes.
    accounts : AccountStore
        Where users are kept.
    store : ExpiringStore
        Where sign-ups in progress are kept.
    sessions : SessionService
        Signs users in once finished.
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

    def find(self, tokens: BrowserTokens) -> PendingSignUp | None:
        """Find the sign-up in progress.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.

        Returns
        -------
        PendingSignUp | None
            The sign-up, or None when there is none or it expired.
        """
        if tokens.pending is None:
            return None
        value: str | None = self._store.get(self._key(tokens.pending))
        return None if value is None else PendingSignUp.model_validate_json(value)

    def begin_with_password(self, email: str, password: str, locale: Locale) -> BrowserTokens:
        """Start signing up with an email address and a password.

        The answer is the same when the address is registered already, so that it does not reveal who has an account;
        the owner is told by email instead.

        Parameters
        ----------
        email : str
            Email address as entered.
        password : str
            Password chosen.
        locale : Locale
            Language of the email.

        Returns
        -------
        BrowserTokens
            Tokens for the browser.
        """
        pending: PendingSignUp = PendingSignUp(
            step=PendingStep.VERIFY_CODE, email=parse_email(email), password_hash=self._passwords.hash(password)
        )
        return self._send_code(pending, locale)

    def begin_with_profile(self, profile: ProviderProfile) -> BrowserTokens:
        """Start, and where possible finish, the first sign-in with an external account.

        Parameters
        ----------
        profile : ProviderProfile
            What the provider tells about the user.

        Returns
        -------
        BrowserTokens
            Tokens for the browser.
        """
        email: str = (profile.email or "").strip().lower()
        if not profile.is_email_verified or not is_email(email):
            return self._keep(PendingSignUp(step=PendingStep.COMPLETE_EMAIL, email=email, identity=profile.identity))
        if self._accounts.find_by_email(email) is not None:
            return self._keep(PendingSignUp(step=PendingStep.CONFIRM_LINK, email=email, identity=profile.identity))
        return self._register(email, None, profile.identity)

    def set_email(self, tokens: BrowserTokens, email: str, locale: Locale) -> BrowserTokens:
        """Give the email address a provider did not, and send a code to it.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.
        email : str
            Email address as entered.
        locale : Locale
            Language of the email.

        Returns
        -------
        BrowserTokens
            Tokens for the browser.
        """
        pending: PendingSignUp = self._require(tokens, PendingStep.COMPLETE_EMAIL)
        return self._send_code(pending.model_copy(update={"email": parse_email(email)}), locale)

    def send_code(self, tokens: BrowserTokens, locale: Locale) -> BrowserTokens:
        """Send a new code, also in place of the password when linking an external account.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.
        locale : Locale
            Language of the email.

        Returns
        -------
        BrowserTokens
            Tokens for the browser.
        """
        return self._send_code(self._require(tokens, PendingStep.VERIFY_CODE, PendingStep.CONFIRM_LINK), locale)

    def confirm_link(self, tokens: BrowserTokens, password: str) -> BrowserTokens:
        """Link the external account to the registered user, proven by the password.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.
        password : str
            Password of the registered user.

        Returns
        -------
        BrowserTokens
            Tokens for the browser.
        """
        pending: PendingSignUp = self._require(tokens, PendingStep.CONFIRM_LINK)
        self._limiter.count("sign_in", pending.email, self._settings.sign_in_limit)
        account: Account | None = self._accounts.find_by_email(pending.email)
        if not self._passwords.matches(password, None if account is None else account.password_hash):
            raise AuthError(AuthErrorCode.INVALID_CREDENTIALS)
        self._limiter.reset("sign_in", pending.email)
        return self._finish(tokens)

    def verify_code(self, tokens: BrowserTokens, code: str) -> BrowserTokens:
        """Finish the sign-up with the code sent by email.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.
        code : str
            Code as entered.

        Returns
        -------
        BrowserTokens
            Tokens for the browser.
        """
        pending: PendingSignUp = self._require(tokens, PendingStep.VERIFY_CODE)
        key: str = f"code_attempts:{self._key(tokens.pending or '')}"
        attempts: int = self._store.increment(key, datetime.now(UTC) + self._settings.pending_lifetime)
        if attempts > self._settings.code_attempts:
            raise AuthError(AuthErrorCode.RATE_LIMITED)
        entered_hash: str = self._hash_code(tokens.pending or "", code.strip())
        if pending.code_hash is None or not secrets.compare_digest(pending.code_hash, entered_hash):
            raise AuthError(AuthErrorCode.INVALID_CODE)
        return self._finish(tokens)

    def cancel(self, tokens: BrowserTokens) -> None:
        """Give up the sign-up in progress.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.
        """
        if tokens.pending is not None:
            self._store.take(self._key(tokens.pending))

    def _require(self, tokens: BrowserTokens, *steps: PendingStep) -> PendingSignUp:
        pending: PendingSignUp | None = self.find(tokens)
        if pending is None or pending.step not in steps:
            raise AuthError(AuthErrorCode.PENDING_EXPIRED)
        return pending

    def _send_code(self, pending: PendingSignUp, locale: Locale) -> BrowserTokens:
        self._limiter.count("email", pending.email, self._settings.email_limit)
        # A new token for each code starts the attempts again and makes the earlier code worthless.
        token: str = new_secret()
        is_registered: bool = pending.identity is None and self._accounts.find_by_email(pending.email) is not None
        code: str = f"{secrets.randbelow(1_000_000):06}"
        try:
            if is_registered:
                self._composer.send_already_registered(pending.email, self._settings.app_url, locale)
            else:
                minutes: int = int(self._settings.pending_lifetime.total_seconds() // 60)
                self._composer.send_code(pending.email, code, minutes, locale)
        except EmailDeliveryError as error:
            raise AuthError(AuthErrorCode.EMAIL_FAILED) from error
        return self._keep(
            pending.model_copy(
                update={
                    "step": PendingStep.VERIFY_CODE,
                    "code_hash": None if is_registered else self._hash_code(token, code),
                }
            ),
            token,
        )

    def _keep(self, pending: PendingSignUp, token: str | None = None) -> BrowserTokens:
        kept_token: str = token or new_secret()
        expires_at: datetime = datetime.now(UTC) + self._settings.pending_lifetime
        self._store.put(self._key(kept_token), pending.model_dump_json(), expires_at)
        return BrowserTokens(pending=kept_token)

    def _finish(self, tokens: BrowserTokens) -> BrowserTokens:
        value: str | None = self._store.take(self._key(tokens.pending or ""))
        if value is None:
            raise AuthError(AuthErrorCode.PENDING_EXPIRED)
        pending: PendingSignUp = PendingSignUp.model_validate_json(value)
        account: Account | None = self._accounts.find_by_email(pending.email)
        if account is None:
            return self._register(pending.email, pending.password_hash, pending.identity)
        if pending.identity is None:
            # Registered in another browser meanwhile; that password stays the valid one.
            raise AuthError(AuthErrorCode.PENDING_EXPIRED)
        try:
            self._accounts.add_identity(account.account_id, pending.identity)
        except AccountConflictError as error:
            raise AuthError(AuthErrorCode.PROVIDER_ALREADY_LINKED) from error
        return self._sessions.start(account.account_id)

    def _register(self, email: str, password_hash: str | None, identity: Identity | None) -> BrowserTokens:
        try:
            account: Account = self._accounts.create(email, password_hash, identity)
        except AccountConflictError as error:
            raise AuthError(AuthErrorCode.PENDING_EXPIRED) from error
        return self._sessions.start(account.account_id)

    @staticmethod
    def _key(token: str) -> str:
        return f"pending:{hash_secret(token)}"

    @staticmethod
    def _hash_code(token: str, code: str) -> str:
        # Six digits are quickly guessed from their hash alone; the token, which is never stored, prevents it.
        return hash_secret(f"{token}:{code}")
