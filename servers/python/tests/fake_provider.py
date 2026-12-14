from typing import override

from web_auth_server import Identity, OAuthProvider, ProviderError, ProviderProfile


class FakeProvider(OAuthProvider):
    def __init__(self, provider_id: str = "google") -> None:
        self._provider_id: str = provider_id
        self.profile: ProviderProfile | None = None

    @property
    @override
    def provider_id(self) -> str:
        return self._provider_id

    @property
    @override
    def name(self) -> str:
        return self._provider_id.title()

    @override
    def authorization_url(self, state: str, code_challenge: str, redirect_uri: str) -> str:
        return f"https://provider.example/?state={state}"

    @override
    def fetch_profile(self, code: str, code_verifier: str, redirect_uri: str) -> ProviderProfile:
        if self.profile is None:
            raise ProviderError("refused")
        return self.profile

    def know(self, subject: str, email: str | None, is_verified: bool = True) -> None:
        identity: Identity = Identity(provider_id=self._provider_id, subject=subject, label=subject)
        self.profile = ProviderProfile(identity, email, is_verified)
