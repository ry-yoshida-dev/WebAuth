# Protocol

Routes between the screens and the server, under `/api/auth` unless `api_prefix` says otherwise. Bodies are JSON. The
screens and the routes must share one origin: the state of a browser is held in cookies, and requests changing something
are refused unless their `Origin` is that of `app_url`.

| Route | Body | Does |
|-------|------|------|
| `GET /status` | | Reads the status |
| `POST /sign-up` | `email`, `password` | Starts a sign-up and sends a code |
| `POST /sign-in` | `email`, `password` | Signs in |
| `POST /sign-out` | | Signs out |
| `POST /pending/email` | `email` | Gives the address an external service did not, and sends a code |
| `POST /pending/send-code` | | Sends a new code, also in place of the password when linking |
| `POST /pending/code` | `code` | Finishes the sign-up or the linking |
| `POST /pending/link` | `password` | Links the external account to the registered user |
| `DELETE /pending` | | Gives up the sign-up |
| `POST /password/forgot` | `email` | Sends a reset link; answers 204 whether the address is registered or not |
| `POST /password/reset` | `token`, `password` | Chooses a new password and signs out everywhere |
| `POST /password/change` | `current_password`, `new_password` | Changes the password and signs out elsewhere |
| `POST /providers/{id}/authorize` | | Answers `authorization_url`, the page of the service to open |
| `DELETE /providers/{id}` | | Unlinks an external account |
| `GET /callback/{id}` | | Where the service sends the browser back to; redirects to `app_url` |

## Status

Every other route answers with the status that results:

```json
{
  "kind": "signed_out",
  "providers": [{ "provider_id": "google", "name": "Google" }],
  "min_password_length": 12,
  "email": "",
  "identities": [],
  "has_password": false
}
```

`kind` is `signed_out`, `complete_email`, `confirm_link`, `verify_code` or `signed_in`. `identities` holds
`provider_id` and `label` of the external accounts linked, or of the one being signed up with.

## Refusals

A refused request answers with an error status and `{"error": "invalid_code"}`. The reasons are listed in
[auth_error_code.py](../servers/python/src/web_auth_server/auth_error_code.py).

The page's address carries a fragment when coming back from elsewhere: `#auth_error=<reason>` from an external service,
and `#reset_token=<token>` from a reset link.

Emails are written in the first of Japanese and English found in `Accept-Language`.
