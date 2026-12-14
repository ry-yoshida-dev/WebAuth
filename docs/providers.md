# External services

The services given to `WebAuth` appear as buttons in the order given. Register this address at each service as the
redirect address, with the `provider_id` at the end:

```
https://app.example/api/auth/callback/<provider_id>
```

## Ready to use

Each takes the client ID and the client secret issued by the service.

| Class | `provider_id` | Address from the service |
|-------|---------------|--------------------------|
| `GoogleOAuthProvider` | `google` | Trusted for Gmail and Workspace, otherwise confirmed with a code |
| `XOAuthProvider` | `x` | Trusted; needs "Request email from users" in the app settings, or `is_email_requested=False` |
| `FacebookOAuthProvider` | `facebook` | Confirmed with a code |
| `GitHubOAuthProvider` | `github` | Trusted when verified |
| `MicrosoftOAuthProvider` | `microsoft` | Confirmed with a code; `tenant` limits who may sign in |
| `LineOAuthProvider` | `line` | Not given; the user types it |
| `YahooJapanOAuthProvider` | `yahoo_japan` | Confirmed with a code |
| `DiscordOAuthProvider` | `discord` | Trusted when verified |
| `GitLabOAuthProvider` | `gitlab` | Trusted when verified; `base_url` points at a server of your own |
| `SlackOAuthProvider` | `slack` | Confirmed with a code |
| `LinkedInOAuthProvider` | `linkedin` | Trusted when verified |

"Trusted" means a new user is registered without a code. An address that is registered already is never taken over: the
user proves to own that account first, whatever the service says.

Sign in with Apple is not included. It needs a client secret signed anew at intervals, and returns with a form post that
the cookies of this flow are not sent with.

## Any OpenID Connect service

Keycloak, Auth0, Okta and many others publish their endpoints, so the address is enough:

```python
OpenIdConnectProvider(
    provider_id="company",
    name="Company account",
    issuer="https://id.example.com/realms/main",
    client_id=...,
    client_secret=...,
)
```

## Any other OAuth 2.0 service

Describe the service, and where its answer about the user holds each value. For an answer such as
`{"user": {"id": 7, "nick": "ann", "mail": "ann@example.com"}}`:

```python
definition = OAuthProviderDefinition(
    provider_id="my_site",
    name="My Site",
    authorization_endpoint="https://my-site.example/oauth/authorize",
    token_endpoint="https://my-site.example/oauth/token",
    user_endpoint="https://my-site.example/api/me",
    scopes=("read_user",),
    subject_path=("user", "id"),
    label_path=("user", "nick"),
    email_path=("user", "mail"),
    is_pkce_supported=False,
)
StandardOAuthProvider(definition, client_id, client_secret)
```

Leave `is_email_trusted` off unless the service verifies addresses itself; users then confirm theirs with a code.

## Services that need more

Extend `StandardOAuthProvider` and override `parse_profile`, to judge the answer differently, or `read_profile`, to ask
more than one address; `GitHubOAuthProvider` is an example. A service that does not follow the authorization code flow at
all implements `OAuthProvider`.

The button needs nothing more. It shows the first letter of the name unless the page passes an icon under `provider_id`
in `providerIcons` of `AuthScreen`.
