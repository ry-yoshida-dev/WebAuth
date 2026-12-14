import type { SignedInStatus } from "@web-auth/core";

export interface AccountScreenProps {
  readonly status: SignedInStatus;
}
