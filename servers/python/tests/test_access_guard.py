import pytest
from fastapi import FastAPI, WebSocket
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from web_auth_server import AccessGuard

ORIGIN = "http://127.0.0.1:8000"
TOKEN = "secret/+token"
COOKIE = "app_token_8000"
# The test client takes WebSocket addresses relative to a host of its own.
EVENTS = "ws://127.0.0.1:8000/events"


def guarded_app() -> FastAPI:
    app = FastAPI()

    @app.get("/notes")
    def notes(page: int = 0) -> int:
        return page

    @app.post("/notes")
    def add_note() -> str:
        return "added"

    @app.websocket("/events")
    async def events(socket: WebSocket) -> None:
        await socket.accept()
        await socket.send_text("hello")
        await socket.close()

    app.add_middleware(AccessGuard, token=TOKEN, cookie_name=COOKIE)
    return app


@pytest.fixture
def stranger() -> TestClient:
    return TestClient(guarded_app(), base_url=ORIGIN)


@pytest.fixture
def guest() -> TestClient:
    return TestClient(guarded_app(), base_url=ORIGIN, headers={"Cookie": f'{COOKIE}="{TOKEN}"'})


def test_the_address_lets_a_browser_in_and_hides_the_token(stranger: TestClient) -> None:
    address = AccessGuard.address(ORIGIN, TOKEN)
    answer = stranger.get(address.replace("/?", "/notes?page=3&"), follow_redirects=False)
    assert answer.status_code == 303
    assert answer.headers["location"] == "/notes?page=3"
    cookie = answer.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert stranger.get("/notes?page=3").json() == 3


@pytest.mark.parametrize("path", ["/notes", "/notes?token=wrong", "/notes?token=%E3%81%82"])
def test_requests_without_the_token_are_refused(stranger: TestClient, path: str) -> None:
    answer = stranger.get(path)
    assert answer.status_code == 403
    assert answer.text == AccessGuard.FORBIDDEN_MESSAGE


def test_the_application_words_the_refusal() -> None:
    client = TestClient(AccessGuard(guarded_app(), TOKEN, "other", forbidden_message="Start my-app."), base_url=ORIGIN)
    assert client.get("/notes").text == "Start my-app."


@pytest.mark.parametrize("origin", ["http://evil.example", "http://127.0.0.1:9000", "null"])
def test_changes_asked_for_by_other_origins_are_refused(guest: TestClient, origin: str) -> None:
    assert guest.post("/notes", headers={"Origin": origin}).status_code == 403


@pytest.mark.parametrize("headers", [{}, {"Origin": ORIGIN}])
def test_changes_asked_for_by_the_application_are_served(guest: TestClient, headers: dict[str, str]) -> None:
    assert guest.post("/notes", headers=headers).json() == "added"


def test_websockets_need_the_cookie_and_the_origin(stranger: TestClient, guest: TestClient) -> None:
    with guest.websocket_connect(EVENTS, headers={"Origin": ORIGIN}) as socket:
        assert socket.receive_text() == "hello"
    for client, origin in ((stranger, ORIGIN), (guest, "http://evil.example")):
        with pytest.raises(WebSocketDisconnect), client.websocket_connect(EVENTS, headers={"Origin": origin}):
            pass


def test_the_lifespan_of_the_application_runs() -> None:
    with TestClient(guarded_app(), base_url=ORIGIN) as client:
        assert client.get("/notes").status_code == 403


def test_tokens_differ_and_empty_values_are_refused() -> None:
    assert AccessGuard.new_token() != AccessGuard.new_token()
    for token, cookie in (("", COOKIE), (TOKEN, "")):
        with pytest.raises(ValueError, match="must not be empty"):
            _ = AccessGuard(guarded_app(), token, cookie)
