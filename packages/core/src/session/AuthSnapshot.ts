import type { AuthErrorCode } from "../api/AuthErrorCode.js";
import type { AuthConfig, AuthStatus } from "../api/AuthStatus.js";
import type { AuthNotice } from "./AuthNotice.js";
import type { AuthView } from "./AuthView.js";

/** State in which the screens can be used. */
export interface ReadyAuthSnapshot {
  readonly phase: "ready";
  readonly status: AuthStatus;
  readonly config: AuthConfig;
  readonly view: AuthView;
  /** Whether a request is under way; further ones are ignored meanwhile. */
  readonly isBusy: boolean;
  readonly error: AuthErrorCode | undefined;
  readonly notice: AuthNotice | undefined;
}

/** State of the sign-in at one moment. */
export type AuthSnapshot = { readonly phase: "loading" } | { readonly phase: "failed"; readonly error: AuthErrorCode } | ReadyAuthSnapshot;
