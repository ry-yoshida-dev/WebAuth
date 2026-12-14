"""Pages standing in for the external services and the user's mailbox."""

from collections.abc import Sequence
from html import escape
from urllib.parse import urlencode

from demo_outbox import DemoOutbox
from demo_provider import DemoProvider
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse

from web_auth_server import AuthSettings

_HEAD: str = """<!doctype html><html lang="ja"><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>WebAuth demo</title>
<style>body{font:16px/1.6 system-ui,sans-serif;max-width:520px;margin:40px auto;padding:0 16px}
.demo{background:#fff3c4;padding:8px 12px;border-radius:8px}
input[type=email]{box-sizing:border-box;width:100%;padding:8px;font:inherit}
button{font:inherit;padding:8px 16px;margin-right:8px}article{border-top:1px solid #ccc;padding:8px 0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}</style>"""


class DemoPages:
    """Pages standing in for the external services and the user's mailbox. Never serve them to others.

    Parameters
    ----------
    settings : AuthSettings
        Settings of the sign-in routes.
    providers : Sequence[DemoProvider]
        Services to stand in for.
    outbox : DemoOutbox
        Emails to show.
    """

    def __init__(self, settings: AuthSettings, providers: Sequence[DemoProvider], outbox: DemoOutbox) -> None:
        self._settings: AuthSettings = settings
        self._providers: dict[str, DemoProvider] = {provider.provider_id: provider for provider in providers}
        self._outbox: DemoOutbox = outbox

    def build_router(self) -> APIRouter:
        """Build the router serving the pages."""
        router: APIRouter = APIRouter(prefix="/demo", include_in_schema=False)
        router.add_api_route("/providers/{provider_id}", self._ask, methods=["GET"])
        router.add_api_route("/providers/{provider_id}/decide", self._decide, methods=["GET"])
        router.add_api_route("/outbox", self._show_outbox, methods=["GET"])
        router.add_api_route("/outbox.json", self._read_outbox, methods=["GET"])
        return router

    def _ask(self, provider_id: str, state: str) -> HTMLResponse:
        name: str = escape(self._find(provider_id).name)
        return HTMLResponse(f"""{_HEAD}
<p class="demo">デモ用の代役です。本物の {name} ではありません。<br>A stand-in for the demo, not the real {name}.</p>
<form action="/demo/providers/{escape(provider_id)}/decide">
<input type="hidden" name="state" value="{escape(state)}">
<p><label>{name} に登録済みとするアドレス / Address registered at {name}
<input type="email" name="email" value="you@example.com" required></label></p>
<p><label><input type="checkbox" name="shared" value="true" checked>
アプリにアドレスを渡す / Share the address with the app</label></p>
<button name="decision" value="allow">許可 / Allow</button>
<button name="decision" value="cancel" formnovalidate>キャンセル / Cancel</button></form>""")

    def _decide(
        self, provider_id: str, state: str, decision: str, email: str = "", shared: bool = False
    ) -> RedirectResponse:
        provider: DemoProvider = self._find(provider_id)
        answer: dict[str, str] = (
            {"code": provider.allow(email, shared)} if decision == "allow" else {"error": "access_denied"}
        )
        query: str = urlencode({**answer, "state": state})
        return RedirectResponse(f"{self._settings.callback_url(provider_id)}?{query}", status_code=303)

    def _show_outbox(self) -> HTMLResponse:
        articles: str = "".join(
            f"<article><b>{escape(message['subject'])}</b><br>{escape(message['recipient'])}"
            + f"<pre>{escape(message['body'])}</pre></article>"
            for message in self._outbox.messages
        )
        return HTMLResponse(
            f"""{_HEAD}<h1>デモの受信箱 / Demo mailbox</h1>{articles or "<p>まだ空です / Nothing yet</p>"}"""
        )

    def _read_outbox(self) -> list[dict[str, str]]:
        return self._outbox.messages

    def _find(self, provider_id: str) -> DemoProvider:
        if provider_id not in self._providers:
            raise HTTPException(404)
        return self._providers[provider_id]
