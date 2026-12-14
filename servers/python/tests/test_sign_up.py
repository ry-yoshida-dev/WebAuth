from browser import Browser
from fake_email_sender import FakeEmailSender

EMAIL = "user@example.com"
PASSWORD = "correct horse battery"


def sign_up(browser: Browser, outbox: FakeEmailSender) -> None:
    assert browser.post("sign-up", email=EMAIL, password=PASSWORD).status.kind == "verify_code"
    assert browser.post("pending/code", code=outbox.last_code).status.kind == "signed_in"


def test_registers_once_the_code_is_entered(browser: Browser, outbox: FakeEmailSender) -> None:
    sign_up(browser, outbox)
    status = browser.status()
    assert (status.kind, status.email, status.has_password) == ("signed_in", EMAIL, True)


def test_the_email_follows_the_language(browser: Browser, outbox: FakeEmailSender) -> None:
    browser.post("sign-up", language="ja-JP,en;q=0.8", email=EMAIL, password=PASSWORD)
    assert "確認コード" in outbox.sent[-1][1]
    browser.post("pending/send-code", language="fr, en;q=0.5")
    assert "Your code" in outbox.sent[-1][2]


def test_a_code_stops_working_after_too_many_attempts(browser: Browser, outbox: FakeEmailSender) -> None:
    browser.post("sign-up", email=EMAIL, password=PASSWORD)
    wrong = "000000" if outbox.last_code != "000000" else "111111"
    for _ in range(5):
        assert browser.post("pending/code", code=wrong).status.error == "invalid_code"
    assert browser.post("pending/code", code=outbox.last_code).status.error == "rate_limited"
    browser.post("pending/send-code")
    assert browser.post("pending/code", code=outbox.last_code).status.kind == "signed_in"


def test_a_registered_address_is_not_revealed(
    browser: Browser, other_browser: Browser, outbox: FakeEmailSender
) -> None:
    sign_up(browser, outbox)
    answer = other_browser.post("sign-up", email=EMAIL, password="another password")
    assert answer.status.kind == "verify_code"
    assert "already registered" in outbox.sent[-1][2]
    assert other_browser.post("pending/code", code="123456").status.error == "invalid_code"


def test_refuses_bad_input(browser: Browser) -> None:
    assert browser.post("sign-up", email="user@example", password=PASSWORD).status.error == "invalid_email"
    assert browser.post("sign-up", email="a,b@example.com", password=PASSWORD).status.error == "invalid_email"
    assert browser.post("sign-up", email=EMAIL, password="short").status.error == "invalid_password_length"


def test_reports_an_email_that_cannot_be_sent(browser: Browser, outbox: FakeEmailSender) -> None:
    outbox.is_broken = True
    assert browser.post("sign-up", email=EMAIL, password=PASSWORD).status.error == "email_failed"


def test_a_sign_up_can_be_cancelled(browser: Browser) -> None:
    browser.post("sign-up", email=EMAIL, password=PASSWORD)
    assert browser.delete("pending").status.kind == "signed_out"


def test_emails_to_one_address_are_limited(browser: Browser) -> None:
    for _ in range(5):
        browser.post("sign-up", email=EMAIL, password=PASSWORD)
    assert browser.post("sign-up", email=EMAIL, password=PASSWORD).status.error == "rate_limited"
