# examples/web

## Overview

Demo page: the sign-in screens against the [example server](../../servers/python/examples). Emails appear in a demo mailbox,
and external services without credentials are played by a stand-in.

## Components

| Component | Responsibility |
|-----------|----------------|
| [index.html](index.html) | Page shell |
| [package.json](package.json) | Dependencies and scripts |
| [src](src/README.md) | Page sources |
| [tsconfig.json](tsconfig.json) | TypeScript configuration |
| [vite.config.ts](vite.config.ts) | Vite configuration, passing `/api` and `/demo` on to the server |

## Examples

From the repository root, after the steps under Development in the [README.md](../../README.md):

```bash
(cd servers/python && uv run python examples/serve_example.py) &
npm run dev --workspace examples/web
```

Set the credentials of a service, named after its identifier, to use the real one:

```bash
export GOOGLE_CLIENT_ID=... GOOGLE_CLIENT_SECRET=...
```

Register `http://localhost:5173/api/auth/callback/google` as its redirect address.
