# web-auth-server

## Overview

FastAPI routes for signing in with email and with external accounts, and a guard for applications on the user's own
machine. The server keeps every secret: browsers only hold
random tokens in cookies that scripts cannot read, and passwords are hashed with Argon2id.

## Components

| Component | Responsibility |
|-----------|----------------|
| [src/web_auth_server](src/web_auth_server/README.md) | The package |
| [examples](examples/README.md) | Server for the demo page |
| [tests](tests/README.md) | Tests |
| [pyproject.toml](pyproject.toml) | Package metadata, dependencies and tool settings |
| [uv.lock](uv.lock) | Exact versions of the dependencies |
| [.python-version](.python-version) | Python version for development |
| [LICENSE](LICENSE) | The repository's license, shipped in the package |

## Examples

The user signed in, in the application's own routes. Changes asked for by other sites are refused:

```python
@app.post("/notes")
def add_note(account: Annotated[Account, Depends(auth.current_account)]) -> str:
    return account.account_id
```

Users kept in the application's own database, and limits and lifetimes of its own:

```python
settings = AuthSettings(
    app_url="https://app.example/",
    app_name="My App",
    session_lifetime=timedelta(days=30),
    sign_in_limit=RateLimit(5, timedelta(minutes=10)),
)
WebAuth(settings, email_sender, accounts=MyAccountStore(), expiring_store=MyExpiringStore(), providers=providers)
```

An application one user starts on their own machine needs no accounts. Only browsers that opened the printed address can
use it, and pages of other sites cannot:

```python
token = AccessGuard.new_token()
app.add_middleware(AccessGuard, token=token, cookie_name="my_app_token_8000")
print(AccessGuard.address("http://127.0.0.1:8000", token))
```

Requests are limited per client address. Behind a reverse proxy, run uvicorn with `--proxy-headers` and
`--forwarded-allow-ips` set to the proxy, or every user counts as one client.
