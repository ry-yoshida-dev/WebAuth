"""Entry point: signing in, added to a FastAPI application."""

from collections.abc import Sequence
from pathlib import Path
from typing import Self

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .auth_error import AuthError
from .auth_settings import AuthSettings
from .email_composer import EmailComposer
from .email_sender import EmailSender
from .http import AuthRoutes
from .models import Account
from .oauth_provider import OAuthProvider
from .services import (
    PasswordHashing,
    PasswordService,
    ProviderService,
    RateLimiter,
    SessionService,
    SignUpService,
)
from .storage import AccountStore, ExpiringStore, SqliteAccountStore, SqliteDatabase, SqliteExpiringStore


class WebAuth:
    """Signing in, added to a FastAPI application.

    Parameters
    ----------
    settings : AuthSettings
        Settings of the routes.
    email_sender : EmailSender
        How emails are sent.
    accounts : AccountStore
        Where registered users are kept.
    expiring_store : ExpiringStore
        Where sign-ins, codes and counters are kept. Every process serving the application must share it.
    providers : Sequence[OAuthProvider]
        External services users can sign in with, in the order shown.
    """

    def __init__(
        self,
        settings: AuthSettings,
        email_sender: EmailSender,
        accounts: AccountStore,
        expiring_store: ExpiringStore,
        providers: Sequence[OAuthProvider] = (),
    ) -> None:
        sessions: SessionService = SessionService(accounts, expiring_store, settings.session_lifetime)
        hashing: PasswordHashing = PasswordHashing(settings.min_password_length, settings.max_password_length)
        limiter: RateLimiter = RateLimiter(expiring_store)
        composer: EmailComposer = EmailComposer(email_sender, settings.app_name)
        sign_ups: SignUpService = SignUpService(
            settings, accounts, expiring_store, sessions, hashing, limiter, composer
        )
        self._routes: AuthRoutes = AuthRoutes(
            settings,
            sessions,
            sign_ups,
            PasswordService(settings, accounts, expiring_store, sessions, hashing, limiter, composer),
            ProviderService(settings, providers, accounts, expiring_store, sessions, sign_ups),
            limiter,
        )

    @classmethod
    def with_sqlite(
        cls,
        settings: AuthSettings,
        email_sender: EmailSender,
        path: Path | None,
        providers: Sequence[OAuthProvider] = (),
    ) -> Self:
        """Keep everything in one SQLite file.

        Parameters
        ----------
        settings : AuthSettings
            Settings of the routes.
        email_sender : EmailSender
            How emails are sent.
        path : Path | None
            File to open, created when missing, or None to keep everything in memory.
        providers : Sequence[OAuthProvider]
            External services users can sign in with, in the order shown.

        Returns
        -------
        Self
            Signing in, ready to install.
        """
        database: SqliteDatabase = SqliteDatabase(path)
        return cls(settings, email_sender, SqliteAccountStore(database), SqliteExpiringStore(database), providers)

    def install(self, app: FastAPI) -> None:
        """Add the routes to an application.

        Parameters
        ----------
        app : FastAPI
            Application to add them to.
        """
        app.include_router(self._routes.build_router())
        app.add_exception_handler(AuthError, self._answer_refusal)

    def current_account(self, request: Request) -> Account:
        """Find the user signed in, for use with ``Depends`` in the application's own routes.

        Answers 401 when signed out, and 403 when another site asks for a change.

        Parameters
        ----------
        request : Request
            Request of the browser.

        Returns
        -------
        Account
            The user.
        """
        return self._routes.require_account(request)

    def find_current_account(self, request: Request) -> Account | None:
        """Find the user signed in, for routes that also serve signed-out visitors.

        Parameters
        ----------
        request : Request
            Request of the browser.

        Returns
        -------
        Account | None
            The user, or None when signed out.
        """
        return self._routes.find_account(request)

    @staticmethod
    def _answer_refusal(_: Request, error: Exception) -> JSONResponse:
        if not isinstance(error, AuthError):
            raise error
        return JSONResponse({"error": error.code.value}, status_code=error.code.http_status)
