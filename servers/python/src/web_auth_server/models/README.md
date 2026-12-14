# models

## Overview

Data the services work on.

## Components

| Component | Responsibility |
|-----------|----------------|
| [account.py](account.py) | Registered user |
| [browser_tokens.py](browser_tokens.py) | Secrets a browser holds in its cookies |
| [identity.py](identity.py) | Account of a user at an external provider |
| [pending_authorization.py](pending_authorization.py) | Visit to the page of a provider that has not returned yet |
| [pending_sign_up.py](pending_sign_up.py) | Sign-up that still needs something from the user |
| [pending_step.py](pending_step.py) | What is still needed to finish a sign-up |
| [provider_profile.py](provider_profile.py) | What a provider tells about a user |
