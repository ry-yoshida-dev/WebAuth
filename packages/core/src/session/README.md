# session

## Overview

State of the sign-in, independent of how it is shown.

## Components

| Component | Responsibility |
|-----------|----------------|
| [AuthNotice.ts](AuthNotice.ts) | Something that worked and that the screen alone does not show |
| [AuthSession.test.ts](AuthSession.test.ts) | Tests of `AuthSession` |
| [AuthSession.ts](AuthSession.ts) | The state, and everything the user can do about it |
| [AuthSnapshot.ts](AuthSnapshot.ts) | The state at one moment |
| [AuthView.ts](AuthView.ts) | Screens the server does not need to know about |
| [ReturnFragment.test.ts](ReturnFragment.test.ts) | Tests of `ReturnFragment` |
| [ReturnFragment.ts](ReturnFragment.ts) | What the page's address holds when coming back from an email or an external service |
