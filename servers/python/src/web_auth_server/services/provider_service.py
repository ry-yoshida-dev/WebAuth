"""Signing in with external accounts, and linking them."""

import base64
import hashlib
import logging
from collections.abc import Sequence
from datetime import UTC, datetime

from ..auth_error import AuthError
from ..auth_error_code import AuthErrorCode
from ..auth_settings import AuthSettings
from ..models import Account, BrowserTokens, PendingAuthorization, ProviderProfile
from ..oauth_provider import OAuthProvider
from ..provider_error import ProviderError
from ..storage import AccountConflictError, AccountStore, ExpiringStore
from .secret import hash_secret, new_secret
from .session_service import SessionService
from .sign_up_service import SignUpService

_LOGGER: logging.Logger = logging.getLogger(__name__)


class ProviderService:
    """Signs users in with external accounts, and links them.

    Parameters
    ----------
    settings : AuthSettings
        Settings of the routes.
    providers : Sequence[OAuthProvider]
        Services users can sign in with, in the order shown.
    accounts : AccountStore
        Where users are kept.
    store : ExpiringStore
        Where visits to providers are kept.
    sessions : SessionService
        Starts and finds sign-ins.
    sign_ups : SignUpService
        Takes over when an external account is new.
    """

    def __init__(
        self,
        settings: AuthSettings,
        providers: Sequence[OAuthProvider],
        accounts: AccountStore,
        store: ExpiringStore,
        sessions: SessionService,
        sign_ups: SignUpService,
    ) -> None:
        self._settings: AuthSettings = settings
        self._providers: dict[str, OAuthProvider] = {provider.provider_id: provider for provider in providers}
        if len(self._providers) != len(providers):
            raise ValueError("providers must have different identifiers")
        self._accounts: AccountStore = accounts
        self._store: ExpiringStore = store
        self._sessions: SessionService = sessions
        self._sign_ups: SignUpService = sign_ups

    @property
    def providers(self) -> tuple[OAuthProvider, ...]:
        """The providers, in the order shown."""
        return tuple(self._providers.values())

    def authorize(self, provider_id: str, tokens: BrowserTokens, state: str) -> str:
        """Prepare a visit to a provider: to sign in, or to link its account when signed in.

        Parameters
        ----------
        provider_id : str
            Identifier of the provider.
        tokens : BrowserTokens
            Tokens of the browser.
        state : str
            New secret the browser keeps in a cookie until it returns.

        Returns
        -------
        str
            Address of the provider's page.
        """
        provider: OAuthProvider = self._require_provider(provider_id)
        account: Account | None = self._sessions.find(tokens)
        pending: PendingAuthorization = PendingAuthorization(
            provider_id=provider_id,
            code_verifier=new_secret(),
            linking_account_id=None if account is None else account.account_id,
        )
        self._store.put(
            self._key(state), pending.model_dump_json(), datetime.now(UTC) + self._settings.authorization_lifetime
        )
        digest: bytes = hashlib.sha256(pending.code_verifier.encode()).digest()
        code_challenge: str = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
        try:
            return provider.authorization_url(state, code_challenge, self._settings.callback_url(provider_id))
        except ProviderError as error:
            raise self._refusal(provider_id, error) from error

    def complete(self, provider_id: str, tokens: BrowserTokens, state: str, code: str) -> BrowserTokens:
        """Finish a visit to a provider.

        Parameters
        ----------
        provider_id : str
            Identifier of the provider.
        tokens : BrowserTokens
            Tokens of the browser.
        state : str
            Value returned by the provider, already found equal to the browser's cookie.
        code : str
            Code returned by the provider.

        Returns
        -------
        BrowserTokens
            Tokens for the browser.
        """
        provider: OAuthProvider = self._require_provider(provider_id)
        value: str | None = self._store.take(self._key(state))
        pending: PendingAuthorization | None = (
            None if value is None else PendingAuthorization.model_validate_json(value)
        )
        if pending is None or pending.provider_id != provider_id:
            raise AuthError(AuthErrorCode.PROVIDER_FAILED)
        try:
            profile: ProviderProfile = provider.fetch_profile(
                code, pending.code_verifier, self._settings.callback_url(provider_id)
            )
        except ProviderError as error:
            raise self._refusal(provider_id, error) from error
        owner: Account | None = self._accounts.find_by_identity(provider_id, profile.identity.subject)
        if pending.linking_account_id is not None:
            self._link(pending.linking_account_id, tokens, profile, owner)
            return tokens
        if owner is not None:
            return self._sessions.start(owner.account_id)
        return self._sign_ups.begin_with_profile(profile)

    def unlink(self, provider_id: str, tokens: BrowserTokens) -> None:
        """Remove the external account of the user signed in.

        Parameters
        ----------
        provider_id : str
            Identifier of the provider, which may have been switched off since it was linked.
        tokens : BrowserTokens
            Tokens of the browser.
        """
        account: Account = self._sessions.require(tokens)
        if not self._accounts.remove_identity(account.account_id, provider_id):
            raise AuthError(AuthErrorCode.LAST_SIGN_IN_METHOD)

    def _link(
        self, linking_account_id: str, tokens: BrowserTokens, profile: ProviderProfile, owner: Account | None
    ) -> None:
        account: Account = self._sessions.require(tokens)
        if account.account_id != linking_account_id:
            raise AuthError(AuthErrorCode.NOT_SIGNED_IN)
        if owner is not None:
            if owner.account_id == account.account_id:
                return
            raise AuthError(AuthErrorCode.IDENTITY_TAKEN)
        try:
            self._accounts.add_identity(account.account_id, profile.identity)
        except AccountConflictError as error:
            raise AuthError(AuthErrorCode.PROVIDER_ALREADY_LINKED) from error

    def _require_provider(self, provider_id: str) -> OAuthProvider:
        provider: OAuthProvider | None = self._providers.get(provider_id)
        if provider is None:
            raise AuthError(AuthErrorCode.UNKNOWN_PROVIDER)
        return provider

    @staticmethod
    def _refusal(provider_id: str, error: ProviderError) -> AuthError:
        _LOGGER.warning("Signing in with %s failed: %s", provider_id, error)
        return AuthError(AuthErrorCode.PROVIDER_FAILED)

    @staticmethod
    def _key(state: str) -> str:
        return f"authorization:{hash_secret(state)}"
