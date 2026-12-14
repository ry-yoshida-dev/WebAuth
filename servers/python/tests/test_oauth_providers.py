import base64
from collections.abc import Callable
from urllib.parse import parse_qs, urlsplit

import httpx2
import pytest

from web_auth_server import (
    DiscordOAuthProvider,
    FacebookOAuthProvider,
    GitHubOAuthProvider,
    GitLabOAuthProvider,
    GoogleOAuthProvider,
    LineOAuthProvider,
    LinkedInOAuthProvider,
    MicrosoftOAuthProvider,
    OAuthProviderDefinition,
    OpenIdConnectProvider,
    ProviderError,
    SlackOAuthProvider,
    StandardOAuthProvider,
    XOAuthProvider,
    YahooJapanOAuthProvider,
)

type Json = dict[str, "Json"] | list["Json"] | str | int | bool | None
type Create = Callable[[str, str, httpx2.BaseTransport], StandardOAuthProvider]


class Service(httpx2.MockTransport):
    """Answers with the token, then with the user."""

    def __init__(self, *answers: Json, status: int = 200) -> None:
        self.requests: list[httpx2.Request] = []
        self._answers: list[Json] = list(answers)
        self._status: int = status
        super().__init__(self._answer)

    def _answer(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(request)
        return httpx2.Response(self._status, json=self._answers[len(self.requests) - 1])


TOKEN: Json = {"access_token": "token"}
OIDC: dict[str, Json] = {"sub": "7", "name": "Name", "email": "a@example.com", "email_verified": True}
DEFINITION = OAuthProviderDefinition(
    "site", "Site", "https://site.example/a", "https://site.example/t", "https://site.example/u", ("read",)
)


@pytest.mark.parametrize(
    ("create", "user", "subject", "label", "is_verified"),
    [
        (GoogleOAuthProvider, OIDC, "7", "a@example.com", False),
        (GoogleOAuthProvider, {**OIDC, "hd": "example.com"}, "7", "a@example.com", True),
        (GoogleOAuthProvider, {**OIDC, "email": "a@gmail.com"}, "7", "a@gmail.com", True),
        (
            XOAuthProvider,
            {"data": {"id": "7", "username": "handle", "confirmed_email": "a@example.com"}},
            "7",
            "handle",
            True,
        ),
        (
            XOAuthProvider,
            {"data": {"id": "7", "username": "handle"}},
            "7",
            "handle",
            False,
        ),
        (
            FacebookOAuthProvider,
            {"id": "7", "name": "Name", "email": "a@example.com"},
            "7",
            "Name",
            False,
        ),
        (LineOAuthProvider, {"sub": "7", "name": "Name"}, "7", "Name", False),
        (
            DiscordOAuthProvider,
            {"id": "7", "username": "handle", "email": "a@example.com", "verified": True},
            "7",
            "handle",
            True,
        ),
        (MicrosoftOAuthProvider, OIDC, "7", "Name", False),
        (GitLabOAuthProvider, {**OIDC, "nickname": "nick"}, "7", "nick", True),
        (SlackOAuthProvider, OIDC, "7", "Name", False),
        (LinkedInOAuthProvider, {**OIDC, "email_verified": "true"}, "7", "Name", True),
        (YahooJapanOAuthProvider, {**OIDC, "nickname": "nick"}, "7", "nick", False),
    ],
)
def test_reads_the_user(
    create: Callable[..., StandardOAuthProvider], user: Json, subject: str, label: str, is_verified: bool
) -> None:
    profile = create("id", "secret", transport=Service(TOKEN, user)).fetch_profile(
        "code", "verifier", "https://app.example/cb"
    )
    assert (profile.identity.subject, profile.identity.label) == (subject, label)
    assert profile.is_email_verified is is_verified


def test_github_reads_the_primary_address() -> None:
    emails: Json = [
        {"email": "old@example.com", "primary": False, "verified": True},
        {"email": "a@example.com", "primary": True, "verified": True},
    ]
    service = Service(TOKEN, {"id": 7, "login": "handle", "email": None}, emails)
    profile = GitHubOAuthProvider("id", "secret", service).fetch_profile("code", "verifier", "https://app.example/cb")
    assert (profile.identity.subject, profile.email, profile.is_email_verified) == ("7", "a@example.com", True)


def test_sends_the_secret_where_the_service_expects_it() -> None:
    form_service = Service(TOKEN, OIDC)
    GoogleOAuthProvider("id", "secret", form_service).fetch_profile("code", "verifier", "https://app.example/cb")
    form = parse_qs(form_service.requests[0].content.decode())
    assert (form["client_secret"], form["code_verifier"]) == (["secret"], ["verifier"])
    basic_service = Service(TOKEN, {"data": {"id": "7", "username": "handle"}})
    XOAuthProvider("id", "secret", transport=basic_service).fetch_profile("code", "v", "https://app.example/cb")
    expected = base64.b64encode(b"id:secret").decode()
    assert basic_service.requests[0].headers["Authorization"] == f"Basic {expected}"
    assert b"secret" not in basic_service.requests[0].content


def test_builds_the_address_of_the_page() -> None:
    query = parse_qs(
        urlsplit(GoogleOAuthProvider("id", "secret").authorization_url("s", "c", "https://app.example/cb")).query
    )
    assert (query["state"], query["code_challenge"], query["code_challenge_method"]) == (["s"], ["c"], ["S256"])
    assert "code_challenge" not in FacebookOAuthProvider("id", "secret").authorization_url("s", "c", "https://a/cb")


@pytest.mark.parametrize(
    "service",
    [Service({"error": "bad"}), Service(TOKEN, {"name": "no id"}), Service(TOKEN, "text"), Service({}, status=500)],
)
def test_reports_unexpected_answers(service: Service) -> None:
    with pytest.raises(ProviderError):
        StandardOAuthProvider(DEFINITION, "id", "secret", service).fetch_profile("code", "v", "https://app.example/cb")


def test_finds_the_endpoints_of_an_open_id_connect_service() -> None:
    found: dict[str, Json] = {
        "issuer": "https://id.example",
        "authorization_endpoint": "https://id.example/a",
        "token_endpoint": "https://id.example/t",
        "userinfo_endpoint": "https://id.example/u",
        "code_challenge_methods_supported": ["S256"],
    }
    service = Service(found, TOKEN, OIDC)
    provider = OpenIdConnectProvider(
        "sso", "SSO", "https://id.example", "id", "secret", is_email_trusted=True, transport=service
    )
    assert provider.authorization_url("s", "c", "https://app.example/cb").startswith("https://id.example/a?")
    assert provider.fetch_profile("code", "v", "https://app.example/cb").is_email_verified
    assert service.requests[1].headers["Authorization"].startswith("Basic ")
    impostor = OpenIdConnectProvider("sso", "SSO", "https://other.example", "id", "s", transport=Service(found))
    with pytest.raises(ProviderError):
        impostor.authorization_url("s", "c", "https://app.example/cb")


def test_refuses_unusable_definitions() -> None:
    with pytest.raises(ValueError, match="provider_id"):
        OAuthProviderDefinition("My Site", "Site", "https://a", "https://a", "https://a", ())
    with pytest.raises(ValueError, match="https"):
        OAuthProviderDefinition("site", "Site", "http://a", "https://a", "https://a", ())
