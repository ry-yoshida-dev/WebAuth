import pytest
from browser import ORIGIN, Browser
from fake_email_sender import FakeEmailSender
from fake_provider import FakeProvider
from fastapi import FastAPI

from web_auth_server import AuthSettings, WebAuth


@pytest.fixture
def outbox() -> FakeEmailSender:
    return FakeEmailSender()


@pytest.fixture
def google() -> FakeProvider:
    return FakeProvider("google")


@pytest.fixture
def line() -> FakeProvider:
    return FakeProvider("line")


@pytest.fixture
def web_auth(outbox: FakeEmailSender, google: FakeProvider, line: FakeProvider) -> WebAuth:
    return WebAuth.with_sqlite(AuthSettings(f"{ORIGIN}/", "Test"), outbox, None, [google, line])


@pytest.fixture
def app(web_auth: WebAuth) -> FastAPI:
    app = FastAPI()
    web_auth.install(app)
    return app


@pytest.fixture
def browser(app: FastAPI) -> Browser:
    return Browser(app)


@pytest.fixture
def other_browser(app: FastAPI) -> Browser:
    return Browser(app)
