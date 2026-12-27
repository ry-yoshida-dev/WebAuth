# web_auth_server

## Overview

Package of the server; [\_\_init\_\_.py](__init__.py) is the public API and [web_auth.py](web_auth.py) the entry point.

## Components

| Component | Responsibility |
|-----------|----------------|
| [access_guard.py](access_guard.py) | Access to an application running on the user's own machine, by a token in its address |
| [auth_error.py](auth_error.py) | Error raised when a request is refused |
| [auth_error_code.py](auth_error_code.py) | Reasons a request is refused, as sent to the browser |
| [auth_settings.py](auth_settings.py) | Settings of the sign-in routes |
| [authorization_code_client.py](authorization_code_client.py) | HTTP side of the OAuth 2.0 authorization code flow |
| [auth_mailer.py](auth_mailer.py) | Writing and sending of the emails, in each language |
| [email_delivery_error.py](email_delivery_error.py) | Error raised when an email could not be sent |
| [email_sender.py](email_sender.py) | How emails leave the server |
| [email_senders](email_senders/README.md) | Ways of sending emails |
| [http](http/README.md) | HTTP side of the server |
| [locale.py](locale.py) | Languages the emails are written in |
| [models](models/README.md) | Data the services work on |
| [oauth_provider.py](oauth_provider.py) | External service users can sign in with |
| [oauth_provider_definition.py](oauth_provider_definition.py) | What has to be known about an external service to sign in with it |
| [oauth_providers](oauth_providers/README.md) | External services ready to sign in with |
| [open_id_connect_provider.py](open_id_connect_provider.py) | External service found by its OpenID Connect address |
| [provider_error.py](provider_error.py) | Error raised when a provider does not answer as expected |
| [rate_limit.py](rate_limit.py) | Limit on how often something may happen |
| [services](services/README.md) | What the routes do, independent of HTTP |
| [standard_oauth_provider.py](standard_oauth_provider.py) | External service working from its definition alone |
| [storage](storage/README.md) | Where users and short-lived values are kept |
| [web_auth.py](web_auth.py) | Entry point: signing in, added to a FastAPI application |
| [py.typed](py.typed) | Marks the package as typed |
