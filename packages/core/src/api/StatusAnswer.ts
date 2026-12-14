import type { AuthConfig, AuthStatus } from "./AuthStatus.js";

/** What the server answers with after every change. */
export interface StatusAnswer {
  readonly status: AuthStatus;
  readonly config: AuthConfig;
}
