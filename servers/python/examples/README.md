# examples

## Overview

Server for the [demo page](../../../examples/web), with stand-ins for the external services and the mailbox.

## Components

| Component | Responsibility |
|-----------|----------------|
| [demo_outbox.py](demo_outbox.py) | Emails kept for the demo instead of being sent |
| [demo_pages.py](demo_pages.py) | Pages standing in for the external services and the user's mailbox |
| [demo_provider.py](demo_provider.py) | External service made up for the demo |
| [serve_example.py](serve_example.py) | Serve the sign-in routes for the demo page, on this computer only |

## Examples

```bash
uv run python examples/serve_example.py
```
