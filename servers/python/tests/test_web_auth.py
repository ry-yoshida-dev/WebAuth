from typing import Annotated

import pytest
from browser import ORIGIN, Browser
from fake_email_sender import FakeEmailSender
from fastapi import Depends, FastAPI
from test_sign_up import EMAIL, PASSWORD, sign_up

from web_auth_server import Account, AuthSettings, WebAuth


def test_other_sites_cannot_ask_for_changes(browser: Browser) -> None:
    answer = browser.post("sign-in", origin="https://evil.example", email=EMAIL, password=PASSWORD)
    assert (answer.code, answer.status.error) == (403, "forbidden_origin")


def test_the_application_reads_the_user(
    app: FastAPI, web_auth: WebAuth, browser: Browser, outbox: FakeEmailSender
) -> None:
    def read_me(account: Annotated[Account, Depends(web_auth.current_account)]) -> str:
        return account.email

    app.add_api_route("/me", read_me, methods=["GET", "POST"])
    assert browser.client.get("/me").status_code == 401
    sign_up(browser, outbox)
    assert browser.client.get("/me").json() == EMAIL
    assert browser.client.post("/me").status_code == 403
    assert browser.client.post("/me", headers={"Origin": ORIGIN}).json() == EMAIL


def test_cookies_are_kept_from_scripts_and_other_sites(browser: Browser) -> None:
    response = browser.client.post(
        "/api/auth/sign-up", json={"email": EMAIL, "password": PASSWORD}, headers={"Origin": ORIGIN}
    )
    cookie = next(value for value in response.headers.get_list("set-cookie") if "web_auth_pending" in value)
    assert cookie.startswith("__Host-")
    assert all(part in cookie for part in ("HttpOnly", "Secure", "SameSite=lax", "Path=/"))


@pytest.mark.parametrize("url", ["http://app.example/", "ftp://app.example/", "https://app.example/#a", "app"])
def test_refuses_unusable_addresses(url: str) -> None:
    with pytest.raises(ValueError, match="app_url"):
        AuthSettings(url, "Test")


def test_the_origin_leaves_out_the_default_port() -> None:
    assert AuthSettings("https://App.example:443/login", "Test").origin == "https://app.example"
    assert AuthSettings("http://localhost:5173/", "Test").origin == "http://localhost:5173"
