from browser import Browser
from fake_email_sender import FakeEmailSender
from test_sign_up import EMAIL, PASSWORD, sign_up

NEW_PASSWORD = "another long password"


def test_signs_in_and_out(browser: Browser, other_browser: Browser, outbox: FakeEmailSender) -> None:
    sign_up(browser, outbox)
    assert other_browser.post("sign-in", email=" User@Example.com", password=PASSWORD).status.kind == "signed_in"
    assert other_browser.post("sign-out").status.kind == "signed_out"
    assert other_browser.status().kind == "signed_out"
    assert browser.status().kind == "signed_in"


def test_a_wrong_password_and_an_unknown_address_look_the_same(
    browser: Browser, other_browser: Browser, outbox: FakeEmailSender
) -> None:
    sign_up(browser, outbox)
    wrong = other_browser.post("sign-in", email=EMAIL, password="wrong")
    unknown = other_browser.post("sign-in", email="nobody@example.com", password="wrong")
    assert wrong == unknown
    assert wrong.status.error == "invalid_credentials"


def test_password_entries_are_limited(browser: Browser, other_browser: Browser, outbox: FakeEmailSender) -> None:
    sign_up(browser, outbox)
    for _ in range(10):
        other_browser.post("sign-in", email=EMAIL, password="wrong")
    assert other_browser.post("sign-in", email=EMAIL, password=PASSWORD).status.error == "rate_limited"


def test_a_reset_link_works_once_and_signs_out_everywhere(
    browser: Browser, other_browser: Browser, outbox: FakeEmailSender
) -> None:
    sign_up(browser, outbox)
    assert other_browser.post("password/forgot", email=EMAIL).code == 204
    token = outbox.last_reset_token
    assert other_browser.post("password/reset", token=token, password="short").status.error == "invalid_password_length"
    assert other_browser.post("password/reset", token=token, password=NEW_PASSWORD).status.kind == "signed_out"
    assert browser.status().kind == "signed_out"
    assert other_browser.post("password/reset", token=token, password=NEW_PASSWORD).status.error == "reset_expired"
    assert other_browser.post("sign-in", email=EMAIL, password=PASSWORD).status.error == "invalid_credentials"
    assert other_browser.post("sign-in", email=EMAIL, password=NEW_PASSWORD).status.kind == "signed_in"


def test_a_reset_for_an_unknown_address_sends_nothing(browser: Browser, outbox: FakeEmailSender) -> None:
    assert browser.post("password/forgot", email="nobody@example.com").code == 204
    assert outbox.sent == []


def test_changing_the_password_signs_out_other_browsers(
    browser: Browser, other_browser: Browser, outbox: FakeEmailSender
) -> None:
    sign_up(browser, outbox)
    other_browser.post("sign-in", email=EMAIL, password=PASSWORD)
    refused = browser.post("password/change", current_password="wrong", new_password=NEW_PASSWORD)
    assert refused.status.error == "invalid_credentials"
    changed = browser.post("password/change", current_password=PASSWORD, new_password=NEW_PASSWORD)
    assert changed.status.kind == "signed_in"
    assert browser.status().kind == "signed_in"
    assert other_browser.status().kind == "signed_out"
