# tests

## Overview

Tests of the server, through its routes where possible.

## Components

| Component | Responsibility |
|-----------|----------------|
| [browser.py](browser.py) | Browser calling the routes, with cookies of its own |
| [conftest.py](conftest.py) | Fixtures: the application, two browsers, the providers and the emails |
| [fake_email_sender.py](fake_email_sender.py) | Email sender keeping the emails |
| [fake_provider.py](fake_provider.py) | Provider answering with a given profile |
| [test_access_guard.py](test_access_guard.py) | Guarding an application with a token in its address |
| [test_oauth_providers.py](test_oauth_providers.py) | Reading the user from each external service |
| [test_password.py](test_password.py) | Signing in with a password, resetting and changing it |
| [test_provider_sign_in.py](test_provider_sign_in.py) | Signing in with and linking external accounts |
| [test_sign_up.py](test_sign_up.py) | Signing up with an email address |
| [test_storage.py](test_storage.py) | The SQLite stores |
| [test_web_auth.py](test_web_auth.py) | Origins, cookies, settings and use by an application |
