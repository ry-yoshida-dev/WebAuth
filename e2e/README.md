# e2e

## Overview

End-to-end tests driving the [demo page](../examples/web) in Chromium with [Playwright](https://playwright.dev), at desktop and
mobile size, against the [example server](../servers/python/examples). Both are started by the tests.

## Components

| Component | Responsibility |
|-----------|----------------|
| [package.json](package.json) | Dependencies and scripts |
| [playwright.config.ts](playwright.config.ts) | Playwright configuration |
| [tests](tests/README.md) | The tests |
| [tsconfig.json](tsconfig.json) | TypeScript configuration |

## Examples

From the repository root, after `npm install`, `npm run build` and `uv sync` in `servers/python`:

```bash
(cd e2e && npx playwright install chromium)   # once
npm run e2e
```
