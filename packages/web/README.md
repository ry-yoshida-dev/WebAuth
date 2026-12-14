# @web-auth/web

## Overview

React sign-in, sign-up and account screens, in Japanese and English. `AuthScreen` shows the right screen for the session of
`useAuthSession`; once signed in, it lets the user manage the ways to sign in.

## Components

| Component | Responsibility |
|-----------|----------------|
| [LICENSE](LICENSE) | The repository's license, shipped in the package |
| [package.json](package.json) | Package metadata and scripts |
| [src](src/README.md) | Sources |
| [tsconfig.build.json](tsconfig.build.json) | TypeScript settings for building `dist` |
| [tsconfig.json](tsconfig.json) | TypeScript settings for type checking |

## Examples

The language follows the browser until the user picks one. An application with a switch of its own passes `language`, and
`messages` replaces single texts:

```tsx
<AuthScreen
  session={session}
  brand="My App"
  language="ja"
  messages={{ ja: { signInLead: "おかえりなさい" } }}
  termsUrl="/terms"
  privacyUrl="/privacy"
/>
```

An icon for a service without a standard one:

```tsx
<AuthScreen session={session} brand="My App" providerIcons={{ my_site: <img src="/my-site.svg" width={20} alt="" /> }} />
```

Colors and font follow custom properties set on any parent; all of them are at the top of
[src/theme/styleSheet.ts](src/theme/styleSheet.ts):

```css
:root {
  --web-auth-accent: #7a3cff;
  --web-auth-accent-soft: #f0eaff;
}
```
