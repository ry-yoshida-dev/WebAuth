"""Settings of the sign-in routes."""

from dataclasses import dataclass
from datetime import timedelta
from urllib.parse import SplitResult, urlsplit

from .rate_limit import RateLimit

_LOCAL_HOSTS: frozenset[str] = frozenset({"localhost", "127.0.0.1", "::1"})


@dataclass(frozen=True)
class AuthSettings:
    """Settings of the sign-in routes.

    Parameters
    ----------
    app_url : str
        Address of the page showing the sign-in screens, as the browser sees it. The routes must be reachable under the
        same origin. HTTPS is required except on the local host.
    app_name : str
        Name of the application, written in the emails.
    api_prefix : str
        Path the routes are placed under.
    session_lifetime : timedelta
        Time a sign-in lasts.
    pending_lifetime : timedelta
        Time allowed to finish a sign-up, and to enter the code sent by email.
    reset_lifetime : timedelta
        Time a password reset link works.
    authorization_lifetime : timedelta
        Time allowed on the page of an external provider.
    min_password_length : int
        Fewest characters of a new password.
    max_password_length : int
        Most characters of a password.
    code_attempts : int
        Number of times one emailed code may be entered.
    sign_in_limit : RateLimit
        Failed password entries allowed per email address.
    email_limit : RateLimit
        Emails sent per address.
    client_limit : RateLimit
        Password entries and emails allowed per client address.
    """

    app_url: str
    app_name: str
    api_prefix: str = "/api/auth"
    session_lifetime: timedelta = timedelta(days=14)
    pending_lifetime: timedelta = timedelta(minutes=10)
    reset_lifetime: timedelta = timedelta(minutes=30)
    authorization_lifetime: timedelta = timedelta(minutes=10)
    min_password_length: int = 12
    max_password_length: int = 128
    code_attempts: int = 5
    sign_in_limit: RateLimit = RateLimit(10, timedelta(minutes=15))
    email_limit: RateLimit = RateLimit(5, timedelta(hours=1))
    client_limit: RateLimit = RateLimit(60, timedelta(minutes=15))

    def __post_init__(self) -> None:
        """Validate the settings."""
        url: SplitResult = urlsplit(self.app_url)
        if url.hostname is None or url.scheme not in {"http", "https"} or url.query or url.fragment:
            raise ValueError("app_url must be an http or https address without a query or fragment")
        if url.scheme == "http" and url.hostname not in _LOCAL_HOSTS:
            raise ValueError("app_url must use https except on the local host")
        if not self.api_prefix.startswith("/") or self.api_prefix.endswith("/"):
            raise ValueError("api_prefix must start with a slash and not end with one")
        if not 1 <= self.min_password_length <= self.max_password_length:
            raise ValueError("min_password_length must be between 1 and max_password_length")
        if self.code_attempts < 1:
            raise ValueError("code_attempts must be at least 1")

    @property
    def origin(self) -> str:
        """Origin of the application, as browsers send it in the ``Origin`` header."""
        url: SplitResult = urlsplit(self.app_url)
        default_port: int = 443 if url.scheme == "https" else 80
        host: str = f"[{url.hostname}]" if ":" in (url.hostname or "") else (url.hostname or "")
        port: str = "" if url.port in {None, default_port} else f":{url.port}"
        return f"{url.scheme}://{host}{port}"

    @property
    def is_https(self) -> bool:
        """Whether the application is served over HTTPS."""
        return self.origin.startswith("https:")

    def callback_url(self, provider_id: str) -> str:
        """Address a provider sends the browser back to, to be registered with the provider.

        Parameters
        ----------
        provider_id : str
            Identifier of the provider.

        Returns
        -------
        str
            The address.
        """
        return f"{self.origin}{self.api_prefix}/callback/{provider_id}"
