# services

## Overview

What the routes do, independent of HTTP.

## Components

| Component | Responsibility |
|-----------|----------------|
| [email_address.py](email_address.py) | Checking of email addresses |
| [password_hashing.py](password_hashing.py) | Checking and hashing of passwords |
| [password_service.py](password_service.py) | Signing in with a password, and changing it |
| [provider_service.py](provider_service.py) | Signing in with external accounts, and linking them |
| [rate_limiter.py](rate_limiter.py) | Counting of events that may only happen so often |
| [secret.py](secret.py) | Random secrets and the hashes they are stored as |
| [session_service.py](session_service.py) | Sign-ins that are in effect |
| [sign_up_service.py](sign_up_service.py) | Sign-ups, from the first step to the registered user |
