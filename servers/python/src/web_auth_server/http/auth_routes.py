"""Routes called by the sign-in screens."""

import secrets
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Header, Request, params
from fastapi.responses import JSONResponse, RedirectResponse, Response

from ..auth_error import AuthError
from ..auth_error_code import AuthErrorCode
from ..auth_settings import AuthSettings
from ..locale import Locale
from ..models import Account, BrowserTokens, PendingSignUp, PendingStep
from ..services import (
    PasswordService,
    ProviderService,
    RateLimiter,
    SessionService,
    SignUpService,
    new_secret,
)
from .authorization_answer import AuthorizationAnswer
from .browser_cookies import BrowserCookies
from .code_request import CodeRequest
from .credentials_request import CredentialsRequest
from .email_request import EmailRequest
from .identity_answer import IdentityAnswer
from .password_change_request import PasswordChangeRequest
from .password_request import PasswordRequest
from .provider_answer import ProviderAnswer
from .reset_request import ResetRequest
from .status_answer import StatusAnswer
from .status_kind import StatusKind

# The standard value, which LINE writes in upper case, and those of LinkedIn.
_CANCELLED_ERRORS: frozenset[str] = frozenset({"access_denied", "user_cancelled_login", "user_cancelled_authorize"})
_SAFE_METHODS: frozenset[str] = frozenset({"GET", "HEAD", "OPTIONS"})


def _read_locale(accept_language: Annotated[str | None, Header()] = None) -> Locale:
    return Locale.from_accept_language(accept_language)


type _RequestLocale = Annotated[Locale, Depends(_read_locale)]


class AuthRoutes:
    """Routes called by the sign-in screens.

    Every route changing something answers with the status that results, so the screens never have to work it out.

    Parameters
    ----------
    settings : AuthSettings
        Settings of the routes.
    sessions : SessionService
        Starts, finds and ends sign-ins.
    sign_ups : SignUpService
        Takes sign-ups to the registered user.
    passwords : PasswordService
        Signs in with a password, and changes it.
    providers : ProviderService
        Signs in with external accounts, and links them.
    limiter : RateLimiter
        Limits what one client may do.
    """

    def __init__(
        self,
        settings: AuthSettings,
        sessions: SessionService,
        sign_ups: SignUpService,
        passwords: PasswordService,
        providers: ProviderService,
        limiter: RateLimiter,
    ) -> None:
        self._settings: AuthSettings = settings
        self._sessions: SessionService = sessions
        self._sign_ups: SignUpService = sign_ups
        self._passwords: PasswordService = passwords
        self._providers: ProviderService = providers
        self._limiter: RateLimiter = limiter
        self._cookies: BrowserCookies = BrowserCookies(settings)
        self._provider_answers: tuple[ProviderAnswer, ...] = tuple(
            ProviderAnswer(provider_id=provider.provider_id, name=provider.name) for provider in providers.providers
        )

    def build_router(self) -> APIRouter:
        """Build the router.

        Returns
        -------
        APIRouter
            Router placed under the prefix of the settings.
        """
        router: APIRouter = APIRouter(
            prefix=self._settings.api_prefix, tags=["auth"], dependencies=[Depends(self.check_origin)]
        )
        costly: list[params.Depends] = [Depends(self._count_client)]
        router.add_api_route("/status", self._read_status, methods=["GET"], response_model=StatusAnswer)
        router.add_api_route(
            "/sign-up", self._sign_up, methods=["POST"], response_model=StatusAnswer, dependencies=costly
        )
        router.add_api_route(
            "/sign-in", self._sign_in, methods=["POST"], response_model=StatusAnswer, dependencies=costly
        )
        router.add_api_route("/sign-out", self._sign_out, methods=["POST"], response_model=StatusAnswer)
        router.add_api_route(
            "/pending/email",
            self._set_pending_email,
            methods=["POST"],
            response_model=StatusAnswer,
            dependencies=costly,
        )
        router.add_api_route(
            "/pending/send-code", self._send_code, methods=["POST"], response_model=StatusAnswer, dependencies=costly
        )
        router.add_api_route("/pending/code", self._verify_code, methods=["POST"], response_model=StatusAnswer)
        router.add_api_route(
            "/pending/link", self._confirm_link, methods=["POST"], response_model=StatusAnswer, dependencies=costly
        )
        router.add_api_route("/pending", self._cancel_pending, methods=["DELETE"], response_model=StatusAnswer)
        router.add_api_route(
            "/password/forgot", self._forget_password, methods=["POST"], status_code=204, dependencies=costly
        )
        router.add_api_route(
            "/password/reset", self._reset_password, methods=["POST"], response_model=StatusAnswer, dependencies=costly
        )
        router.add_api_route(
            "/password/change",
            self._change_password,
            methods=["POST"],
            response_model=StatusAnswer,
            dependencies=costly,
        )
        router.add_api_route(
            "/providers/{provider_id}/authorize",
            self._authorize,
            methods=["POST"],
            response_model=AuthorizationAnswer,
            dependencies=costly,
        )
        router.add_api_route("/providers/{provider_id}", self._unlink, methods=["DELETE"], response_model=StatusAnswer)
        router.add_api_route(
            "/callback/{provider_id}", self._complete_authorization, methods=["GET"], include_in_schema=False
        )
        return router

    def check_origin(self, request: Request) -> None:
        """Refuse changes asked for by other sites.

        Parameters
        ----------
        request : Request
            Request of the browser.
        """
        if request.method not in _SAFE_METHODS and request.headers.get("origin") != self._settings.origin:
            raise AuthError(AuthErrorCode.FORBIDDEN_ORIGIN)

    def find_account(self, request: Request) -> Account | None:
        """Find the user a request comes from.

        Parameters
        ----------
        request : Request
            Request of the browser.

        Returns
        -------
        Account | None
            The user, or None when signed out.
        """
        self.check_origin(request)
        return self._sessions.find(self._cookies.tokens(request))

    def require_account(self, request: Request) -> Account:
        """Find the user a request comes from, refusing when signed out.

        Parameters
        ----------
        request : Request
            Request of the browser.

        Returns
        -------
        Account
            The user.
        """
        self.check_origin(request)
        return self._sessions.require(self._cookies.tokens(request))

    def _count_client(self, request: Request) -> None:
        address: str = "unknown" if request.client is None else request.client.host
        self._limiter.count("client", address, self._settings.client_limit)

    def _read_status(self, request: Request) -> Response:
        return self._answer_status(self._cookies.tokens(request))

    def _sign_up(self, body: CredentialsRequest, locale: _RequestLocale) -> Response:
        return self._answer(self._sign_ups.begin_with_password(body.email, body.password, locale))

    def _sign_in(self, request: Request, body: CredentialsRequest) -> Response:
        tokens: BrowserTokens = self._passwords.sign_in(body.email, body.password)
        self._sessions.end(self._cookies.tokens(request))
        return self._answer(tokens)

    def _sign_out(self, request: Request) -> Response:
        self._sessions.end(self._cookies.tokens(request))
        return self._answer(BrowserTokens())

    def _set_pending_email(self, request: Request, body: EmailRequest, locale: _RequestLocale) -> Response:
        return self._answer(self._sign_ups.set_email(self._cookies.tokens(request), body.email, locale))

    def _send_code(self, request: Request, locale: _RequestLocale) -> Response:
        return self._answer(self._sign_ups.send_code(self._cookies.tokens(request), locale))

    def _verify_code(self, request: Request, body: CodeRequest) -> Response:
        return self._answer(self._sign_ups.verify_code(self._cookies.tokens(request), body.code))

    def _confirm_link(self, request: Request, body: PasswordRequest) -> Response:
        return self._answer(self._sign_ups.confirm_link(self._cookies.tokens(request), body.password))

    def _cancel_pending(self, request: Request) -> Response:
        self._sign_ups.cancel(self._cookies.tokens(request))
        return self._answer(BrowserTokens())

    def _forget_password(self, body: EmailRequest, locale: _RequestLocale, tasks: BackgroundTasks) -> Response:
        email: str = self._passwords.check_reset_request(body.email)
        tasks.add_task(self._passwords.send_reset_link, email, locale)
        return Response(status_code=204, background=tasks)

    def _reset_password(self, body: ResetRequest) -> Response:
        self._passwords.reset(body.token, body.password)
        return self._answer(BrowserTokens())

    def _change_password(self, request: Request, body: PasswordChangeRequest) -> Response:
        tokens: BrowserTokens = self._cookies.tokens(request)
        return self._answer(self._passwords.change(tokens, body.current_password, body.new_password))

    def _authorize(self, request: Request, provider_id: str) -> Response:
        state: str = new_secret()
        url: str = self._providers.authorize(provider_id, self._cookies.tokens(request), state)
        response: Response = JSONResponse(AuthorizationAnswer(authorization_url=url).model_dump())
        self._cookies.write_state(response, state)
        return response

    def _unlink(self, request: Request, provider_id: str) -> Response:
        tokens: BrowserTokens = self._cookies.tokens(request)
        self._providers.unlink(provider_id, tokens)
        return self._answer_status(tokens)

    def _complete_authorization(
        self, request: Request, provider_id: str, state: str = "", code: str = "", error: str = ""
    ) -> Response:
        # The browser is at this address itself, so a refusal goes to the page instead of being shown as JSON.
        response: Response
        try:
            tokens: BrowserTokens = self._complete_visit(request, provider_id, state, code, error)
            response = RedirectResponse(self._settings.app_url, status_code=303)
            self._cookies.write_tokens(response, tokens)
        except AuthError as refusal:
            response = RedirectResponse(f"{self._settings.app_url}#auth_error={refusal.code.value}", status_code=303)
        self._cookies.write_state(response, None)
        return response

    def _complete_visit(self, request: Request, provider_id: str, state: str, code: str, error: str) -> BrowserTokens:
        expected_state: str = self._cookies.state(request)
        if not expected_state or not secrets.compare_digest(expected_state.encode(), state.encode()):
            raise AuthError(AuthErrorCode.PROVIDER_FAILED)
        if error or not code:
            is_cancelled: bool = error.lower() in _CANCELLED_ERRORS
            raise AuthError(AuthErrorCode.PROVIDER_CANCELLED if is_cancelled else AuthErrorCode.PROVIDER_FAILED)
        return self._providers.complete(provider_id, self._cookies.tokens(request), state, code)

    def _answer(self, tokens: BrowserTokens) -> Response:
        response: Response = self._answer_status(tokens)
        self._cookies.write_tokens(response, tokens)
        return response

    def _answer_status(self, tokens: BrowserTokens) -> Response:
        # Cookies are left alone: an answer arriving late must not bring back tokens another tab has replaced.
        return JSONResponse(self._status(tokens).model_dump(mode="json"), headers={"Cache-Control": "no-store"})

    def _status(self, tokens: BrowserTokens) -> StatusAnswer:
        account: Account | None = self._sessions.find(tokens)
        if account is not None:
            return StatusAnswer(
                kind=StatusKind.SIGNED_IN,
                providers=self._provider_answers,
                min_password_length=self._settings.min_password_length,
                email=account.email,
                identities=tuple(IdentityAnswer.from_identity(identity) for identity in account.identities),
                has_password=account.password_hash is not None,
            )
        pending: PendingSignUp | None = self._sign_ups.find(tokens)
        identity: IdentityAnswer | None = (
            None if pending is None or pending.identity is None else IdentityAnswer.from_identity(pending.identity)
        )
        return StatusAnswer(
            kind=StatusKind.SIGNED_OUT if pending is None else self._kind_of(pending.step),
            providers=self._provider_answers,
            min_password_length=self._settings.min_password_length,
            email="" if pending is None else pending.email,
            identities=() if identity is None else (identity,),
            has_password=False,
        )

    @staticmethod
    def _kind_of(step: PendingStep) -> StatusKind:
        match step:
            case PendingStep.COMPLETE_EMAIL:
                return StatusKind.COMPLETE_EMAIL
            case PendingStep.CONFIRM_LINK:
                return StatusKind.CONFIRM_LINK
            case PendingStep.VERIFY_CODE:
                return StatusKind.VERIFY_CODE
