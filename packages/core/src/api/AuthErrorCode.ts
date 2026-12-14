/** Reasons the server gives for refusing a request. */
const serverErrorCodes = [
  "invalid_credentials",
  "invalid_email",
  "invalid_password_length",
  "invalid_code",
  "pending_expired",
  "reset_expired",
  "rate_limited",
  "not_signed_in",
  "forbidden_origin",
  "email_failed",
  "unknown_provider",
  "provider_cancelled",
  "provider_failed",
  "provider_already_linked",
  "identity_taken",
  "last_sign_in_method",
] as const;

type ServerErrorCode = (typeof serverErrorCodes)[number];

/** Why something did not work: refused by the server, the server out of reach, or an answer that makes no sense. */
export type AuthErrorCode = ServerErrorCode | "unreachable" | "unexpected";

/**
 * Read a reason sent by the server.
 *
 * @param value - The value received.
 * @returns The reason, `unexpected` when it is not a known one.
 */
export function parseAuthErrorCode(value: unknown): AuthErrorCode {
  return serverErrorCodes.find((code) => code === value) ?? "unexpected";
}
