# api

## Overview

Calls to the server, and the types of its answers.

## Components

| Component | Responsibility |
|-----------|----------------|
| [AuthClient.ts](AuthClient.ts) | Calls the routes |
| [AuthErrorCode.ts](AuthErrorCode.ts) | Why something did not work |
| [AuthRequestError.ts](AuthRequestError.ts) | Error of a request that did not work |
| [AuthStatus.ts](AuthStatus.ts) | Where the browser is between signed out and signed in |
| [StatusAnswer.ts](StatusAnswer.ts) | Answer of the server after every change |
| [parseStatusAnswer.test.ts](parseStatusAnswer.test.ts) | Tests of `parseStatusAnswer` |
| [parseStatusAnswer.ts](parseStatusAnswer.ts) | Checks and reads that answer |
