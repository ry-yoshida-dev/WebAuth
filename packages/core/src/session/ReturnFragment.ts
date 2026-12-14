import { parseAuthErrorCode, type AuthErrorCode } from "../api/AuthErrorCode.js";

/** What the address of the page holds when coming back from an email or an external service. */
export interface ReturnFragment {
  readonly resetToken: string | undefined;
  readonly error: AuthErrorCode | undefined;
}

/**
 * Read the fragment of the page's address.
 *
 * @param hash - The fragment, with or without its `#`.
 * @returns What it holds, or undefined when it does not come from WebAuth and is left to the application.
 */
export function parseReturnFragment(hash: string): ReturnFragment | undefined {
  const fields: URLSearchParams = new URLSearchParams(hash.replace(/^#/, ""));
  const resetToken: string | null = fields.get("reset_token");
  const error: string | null = fields.get("auth_error");
  if (resetToken === null && error === null) {
    return undefined;
  }
  return { resetToken: resetToken ?? undefined, error: error === null ? undefined : parseAuthErrorCode(error) };
}
