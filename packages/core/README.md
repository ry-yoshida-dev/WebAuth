# @web-auth/core

## Overview

Protocol client and state of the sign-in screens, without React or a page, for building other screens on.

## Components

| Component | Responsibility |
|-----------|----------------|
| [LICENSE](LICENSE) | The repository's license, shipped in the package |
| [package.json](package.json) | Package metadata and scripts |
| [src](src/README.md) | Sources |
| [tsconfig.build.json](tsconfig.build.json) | TypeScript settings for building `dist` |
| [tsconfig.json](tsconfig.json) | TypeScript settings for type checking |

## Examples

```ts
const session = new AuthSession(new AuthClient("/api/auth"), (url) => window.location.assign(url));
session.subscribe(() => console.log(session.getSnapshot()));
await session.load(parseReturnFragment(window.location.hash));
await session.signIn("user@example.com", "correct horse battery");
```
