# http

## Overview

Routes, the cookies, and the shapes of requests and answers.

## Components

| Component | Responsibility |
|-----------|----------------|
| [auth_routes.py](auth_routes.py) | Routes called by the sign-in screens |
| [authorization_answer.py](authorization_answer.py) | Answer: the page of a provider |
| [browser_cookies.py](browser_cookies.py) | Cookies holding the secrets of a browser |
| [code_request.py](code_request.py) | Request body: a code sent by email |
| [connection_kind.py](connection_kind.py) | Types of ASGI connections |
| [credentials_request.py](credentials_request.py) | Request body: an email address and a password |
| [email_request.py](email_request.py) | Request body: an email address |
| [identity_answer.py](identity_answer.py) | Answer: an external account |
| [password_change_request.py](password_change_request.py) | Request body: the passwords before and after a change |
| [password_request.py](password_request.py) | Request body: the password of a registered user |
| [provider_answer.py](provider_answer.py) | Answer: an external service users can sign in with |
| [reset_request.py](reset_request.py) | Request body: a reset link and the new password |
| [status_answer.py](status_answer.py) | Answer: where the browser is, sent after every change |
| [status_kind.py](status_kind.py) | Screens a browser can be at |
