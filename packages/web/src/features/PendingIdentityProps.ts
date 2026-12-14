import type { Identity } from "@web-auth/core";

/** Props of the screens finishing the first sign-in with an external account. */
export interface PendingIdentityProps {
  readonly identity: Identity;
  readonly email: string;
}
