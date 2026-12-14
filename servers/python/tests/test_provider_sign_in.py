from browser import ORIGIN, Browser
from fake_email_sender import FakeEmailSender
from fake_provider import FakeProvider
from test_sign_up import EMAIL, PASSWORD, sign_up


def test_a_verified_address_registers_at_once(browser: Browser, other_browser: Browser, google: FakeProvider) -> None:
    google.know("1", EMAIL)
    assert browser.visit() == f"{ORIGIN}/"
    assert (browser.status().kind, browser.status().has_password) == ("signed_in", False)
    google.know("1", "changed@example.com")
    other_browser.visit()
    assert other_browser.status().email == EMAIL


def test_a_missing_address_is_asked_for(browser: Browser, line: FakeProvider, outbox: FakeEmailSender) -> None:
    line.know("1", None, is_verified=False)
    browser.visit("line")
    assert browser.status().kind == "complete_email"
    assert browser.post("pending/email", email=EMAIL).status.kind == "verify_code"
    assert browser.post("pending/code", code=outbox.last_code).status.kind == "signed_in"
    assert browser.status().identities == [{"provider_id": "line", "label": "1"}]


def test_an_unverified_address_is_never_trusted(
    browser: Browser, other_browser: Browser, google: FakeProvider, outbox: FakeEmailSender
) -> None:
    sign_up(browser, outbox)
    google.know("attacker", EMAIL, is_verified=False)
    other_browser.visit()
    status = other_browser.status()
    assert (status.kind, status.email) == ("complete_email", EMAIL)


def test_a_registered_address_is_linked_only_with_the_password(
    browser: Browser, other_browser: Browser, google: FakeProvider, outbox: FakeEmailSender
) -> None:
    sign_up(browser, outbox)
    google.know("1", EMAIL)
    other_browser.visit()
    assert other_browser.status().kind == "confirm_link"
    assert other_browser.post("pending/link", password="wrong").status.error == "invalid_credentials"
    assert other_browser.post("pending/link", password=PASSWORD).status.kind == "signed_in"
    assert [identity["provider_id"] for identity in browser.status().identities] == ["google"]


def test_a_registered_address_is_linked_with_a_code_instead(
    browser: Browser, other_browser: Browser, google: FakeProvider, outbox: FakeEmailSender
) -> None:
    sign_up(browser, outbox)
    google.know("1", EMAIL)
    other_browser.visit()
    assert other_browser.post("pending/send-code").status.kind == "verify_code"
    assert other_browser.post("pending/code", code=outbox.last_code).status.kind == "signed_in"


def test_links_and_unlinks_when_signed_in(
    browser: Browser, google: FakeProvider, line: FakeProvider, outbox: FakeEmailSender
) -> None:
    google.know("1", EMAIL)
    browser.visit()
    assert browser.delete("providers/google").status.error == "last_sign_in_method"
    line.know("2", None)
    browser.visit("line")
    assert len(browser.status().identities) == 2
    assert browser.delete("providers/google").status.kind == "signed_in"
    assert [identity["provider_id"] for identity in browser.status().identities] == ["line"]


def test_an_external_account_belongs_to_one_user(
    browser: Browser, other_browser: Browser, google: FakeProvider, outbox: FakeEmailSender
) -> None:
    google.know("1", "first@example.com")
    browser.visit()
    sign_up(other_browser, outbox)
    assert other_browser.visit().endswith("#auth_error=identity_taken")


def test_a_return_needs_the_state_of_the_same_browser(
    browser: Browser, other_browser: Browser, google: FakeProvider
) -> None:
    google.know("attacker", "attacker@example.com")
    state = other_browser.begin_visit()
    assert browser.end_visit(state).endswith("#auth_error=provider_failed")
    browser.begin_visit()
    assert browser.end_visit(state).endswith("#auth_error=provider_failed")
    assert browser.status().kind == "signed_out"


def test_a_return_works_once(browser: Browser, google: FakeProvider) -> None:
    google.know("1", EMAIL)
    state = browser.begin_visit()
    assert browser.end_visit(state, "line").endswith("#auth_error=provider_failed")
    assert browser.end_visit(state).endswith("#auth_error=provider_failed")


def test_cancelling_is_told_apart_from_failing(browser: Browser) -> None:
    assert browser.end_visit(browser.begin_visit(), query="error=ACCESS_DENIED").endswith("=provider_cancelled")
    assert browser.end_visit(browser.begin_visit(), query="error=server_error").endswith("=provider_failed")
    assert browser.visit().endswith("=provider_failed")
