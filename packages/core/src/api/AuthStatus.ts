/** External service users can sign in with. */
export interface Provider {
  readonly id: string;
  readonly name: string;
}

/** Account of the user at an external service. */
export interface Identity {
  readonly providerId: string;
  /** Name shown to the user, such as a handle. */
  readonly label: string;
}

/** What the server is set up with. */
export interface AuthConfig {
  /** In the order shown. */
  readonly providers: readonly Provider[];
  readonly minPasswordLength: number;
}

/** Signed in. */
export interface SignedInStatus {
  readonly kind: "signed_in";
  readonly email: string;
  readonly identities: readonly Identity[];
  readonly hasPassword: boolean;
}

/** Where the browser is between signed out and signed in. */
export type AuthStatus =
  | { readonly kind: "signed_out" }
  /** The external service gave no address, or one it does not vouch for, which `email` then holds. */
  | { readonly kind: "complete_email"; readonly identity: Identity; readonly email: string }
  /** The address of the external account is registered already. */
  | { readonly kind: "confirm_link"; readonly identity: Identity; readonly email: string }
  | { readonly kind: "verify_code"; readonly email: string }
  | SignedInStatus;
