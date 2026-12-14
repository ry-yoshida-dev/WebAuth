from dataclasses import dataclass
from urllib.parse import parse_qs, urlsplit

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

ORIGIN = "https://app.example"


class Status(BaseModel):
    kind: str = ""
    email: str = ""
    identities: list[dict[str, str]] = []
    has_password: bool = False
    error: str = ""


class Authorization(BaseModel):
    authorization_url: str


@dataclass(frozen=True)
class Answer:
    code: int
    status: Status


class Browser:
    def __init__(self, app: FastAPI) -> None:
        self.client: TestClient = TestClient(app, base_url=ORIGIN, follow_redirects=False)

    def status(self) -> Status:
        return Status.model_validate_json(self.client.get("/api/auth/status").content)

    def post(self, path: str, origin: str = ORIGIN, language: str = "en", **body: str) -> Answer:
        response = self.client.post(
            f"/api/auth/{path}", json=body, headers={"Origin": origin, "Accept-Language": language}
        )
        return Answer(response.status_code, Status.model_validate_json(response.content or b"{}"))

    def delete(self, path: str) -> Answer:
        response = self.client.delete(f"/api/auth/{path}", headers={"Origin": ORIGIN})
        return Answer(response.status_code, Status.model_validate_json(response.content))

    def begin_visit(self, provider_id: str = "google") -> str:
        response = self.client.post(f"/api/auth/providers/{provider_id}/authorize", headers={"Origin": ORIGIN})
        url = Authorization.model_validate_json(response.content).authorization_url
        return parse_qs(urlsplit(url).query)["state"][0]

    def end_visit(self, state: str, provider_id: str = "google", query: str = "code=c") -> str:
        response = self.client.get(f"/api/auth/callback/{provider_id}?state={state}&{query}")
        assert response.status_code == 303
        return response.headers["location"]

    def visit(self, provider_id: str = "google") -> str:
        return self.end_visit(self.begin_visit(provider_id), provider_id)
