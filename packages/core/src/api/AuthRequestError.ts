import type { AuthErrorCode } from "./AuthErrorCode.js";

/** A request that did not work. */
export class AuthRequestError extends Error {
  override readonly name = "AuthRequestError";

  /**
   * @param code - Why it did not work.
   * @param options - The error causing it, if any.
   */
  constructor(
    readonly code: AuthErrorCode,
    options?: ErrorOptions,
  ) {
    super(code, options);
  }
}
