# WebAuth

## Overview

WebAuth adds signing in to a web application: React screens in Japanese and English, and a FastAPI server keeping the
accounts. Users sign in with an email address and a password, or with an external account; Google, X, Facebook, GitHub,
Microsoft, LINE, Yahoo! JAPAN, Discord, GitLab, Slack and LinkedIn are ready to use, and any other site with OAuth 2.0 or
OpenID Connect is added by describing it ([docs/providers.md](docs/providers.md)).

| Package | Role |
|---------|------|
| [packages/web](packages/web) | React `AuthScreen`: signing in and up, confirming the address, resetting the password, and linking accounts |
| [packages/core](packages/core) | Protocol client and state of the screens, without React |
| [servers/python](servers/python) | Python `WebAuth`: the routes, sessions, passwords and external services |
| [examples/web](examples/web) | Demo page, which needs no credentials |
| [e2e](e2e) | End-to-end tests driving the demo page in a browser |
| [docs](docs) | External services, and the [protocol](docs/protocol.md) between the screens and the server |

## Installation

Python server:

```bash
pip install "web-auth-server @ git+https://github.com/ry-yoshida-dev/WebAuth#subdirectory=servers/python"
```

The npm packages are not on the npm registry: each release attaches them to its GitHub Release. Install both, and
point `@web-auth/web`'s dependency on `@web-auth/core` at the same file:

```json
{
  "dependencies": {
    "@web-auth/core": "https://github.com/ry-yoshida-dev/WebAuth/releases/download/v0.1.0/web-auth-core-0.1.0.tgz",
    "@web-auth/web": "https://github.com/ry-yoshida-dev/WebAuth/releases/download/v0.1.0/web-auth-web-0.1.0.tgz"
  },
  "overrides": {
    "@web-auth/core": "$@web-auth/core"
  }
}
```

## Usage

Add the routes to the application. Secrets come from the environment, never from the code:

```python
import os
from pathlib import Path

from fastapi import FastAPI
from web_auth_server import AuthSettings, GoogleOAuthProvider, SmtpEmailSender, WebAuth, XOAuthProvider

auth = WebAuth.with_sqlite(
    AuthSettings(app_url="https://app.example/", app_name="My App"),
    SmtpEmailSender(
        host="smtp.example.com",
        username=os.environ["SMTP_USERNAME"],
        password=os.environ["SMTP_PASSWORD"],
        sender="My App <no-reply@app.example>",
    ),
    Path("auth.db"),
    providers=[
        GoogleOAuthProvider(os.environ["GOOGLE_CLIENT_ID"], os.environ["GOOGLE_CLIENT_SECRET"]),
        XOAuthProvider(os.environ["X_CLIENT_ID"], os.environ["X_CLIENT_SECRET"]),
    ],
)
app = FastAPI()
auth.install(app)
```

Show the screens until the user is signed in, on the same origin as the routes:

```tsx
import type { ReactElement } from "react";
import { AuthScreen, useAuthSession, useAuthSnapshot } from "@web-auth/web";

function App(): ReactElement {
  const session = useAuthSession();
  const snapshot = useAuthSnapshot(session);
  if (snapshot.phase === "ready" && snapshot.status.kind === "signed_in") {
    return <MyApplication email={snapshot.status.email} />;
  }
  return <AuthScreen session={session} brand="My App" />;
}
```

## Development

Node.js 24 and npm 11.10 or later are required: `.npmrc` skips releases newer than 7 days, a setting older npm would
ignore.

```bash
npm install
npm run build
(cd servers/python && uv sync && uv run python examples/serve_example.py) &
npm run dev --workspace examples/web
```

Pushing a tag such as `v0.1.0` releases the npm packages; every package and the server must carry its version.
GitHub Actions runs the npm `typecheck`, `lint`, `format:check`, `test` and `e2e` scripts, plus ruff, mypy, basedpyright
and pytest for [servers/python](servers/python).
