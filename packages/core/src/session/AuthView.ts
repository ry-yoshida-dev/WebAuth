/** Screen the user chose, among those the server does not need to know about. */
export type AuthView =
  /** The first screen for the status: signing in when signed out, the account when signed in. */
  | { readonly kind: "home" }
  | { readonly kind: "sign_up" }
  | { readonly kind: "forgot_password" }
  | { readonly kind: "reset_sent"; readonly email: string }
  /** Opened from the link in the email, whose token it holds. */
  | { readonly kind: "reset_password"; readonly token: string }
  | { readonly kind: "change_password" };
