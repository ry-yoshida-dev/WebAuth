"""Sign-ins that are in effect."""

from datetime import UTC, datetime, timedelta

from ..auth_error import AuthError
from ..auth_error_code import AuthErrorCode
from ..models import Account, BrowserTokens
from ..storage import AccountStore, ExpiringStore
from .secret import hash_secret, new_secret


class SessionService:
    """Starts, finds and ends sign-ins.

    Parameters
    ----------
    accounts : AccountStore
        Where users are kept.
    store : ExpiringStore
        Where sign-ins are kept.
    lifetime : timedelta
        Time a sign-in lasts.
    """

    def __init__(self, accounts: AccountStore, store: ExpiringStore, lifetime: timedelta) -> None:
        self._accounts: AccountStore = accounts
        self._store: ExpiringStore = store
        self._lifetime: timedelta = lifetime

    def start(self, account_id: str) -> BrowserTokens:
        """Sign a user in.

        Parameters
        ----------
        account_id : str
            The user.

        Returns
        -------
        BrowserTokens
            Tokens for the browser, always new ones so that a token known before the sign-in is worthless.
        """
        token: str = new_secret()
        self._store.put(self._key(token), account_id, datetime.now(UTC) + self._lifetime, self._group(account_id))
        return BrowserTokens(session=token)

    def find(self, tokens: BrowserTokens) -> Account | None:
        """Find the user signed in.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.

        Returns
        -------
        Account | None
            The user, or None when signed out.
        """
        if tokens.session is None:
            return None
        account_id: str | None = self._store.get(self._key(tokens.session))
        return None if account_id is None else self._accounts.find(account_id)

    def require(self, tokens: BrowserTokens) -> Account:
        """Find the user signed in, refusing when there is none.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.

        Returns
        -------
        Account
            The user.

        Raises
        ------
        AuthError
            If signed out.
        """
        account: Account | None = self.find(tokens)
        if account is None:
            raise AuthError(AuthErrorCode.NOT_SIGNED_IN)
        return account

    def end(self, tokens: BrowserTokens) -> None:
        """Sign a browser out.

        Parameters
        ----------
        tokens : BrowserTokens
            Tokens of the browser.
        """
        if tokens.session is not None:
            self._store.take(self._key(tokens.session))

    def end_all(self, account_id: str) -> None:
        """Sign a user out of every browser.

        Parameters
        ----------
        account_id : str
            The user.
        """
        self._store.delete_group(self._group(account_id))

    @staticmethod
    def _key(token: str) -> str:
        return f"session:{hash_secret(token)}"

    @staticmethod
    def _group(account_id: str) -> str:
        return f"sessions:{account_id}"
