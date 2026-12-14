import { AuthRequestError } from "./AuthRequestError.js";
import type { AuthStatus, Identity, Provider } from "./AuthStatus.js";
import type { StatusAnswer } from "./StatusAnswer.js";

type Fields = Readonly<Record<string, unknown>>;

/**
 * Read the status sent by the server.
 *
 * @param value - The JSON value received.
 * @returns The status and what the server is set up with.
 * @throws AuthRequestError when the value is not a status.
 */
export function parseStatusAnswer(value: unknown): StatusAnswer {
  const fields: Fields = parseFields(value);
  return {
    status: parseStatus(fields),
    config: {
      providers: parseList(fields["providers"]).map(parseProvider),
      minPasswordLength: parseNumber(fields["min_password_length"]),
    },
  };
}

function parseStatus(fields: Fields): AuthStatus {
  const identities: readonly Identity[] = parseList(fields["identities"]).map(parseIdentity);
  const email: string = parseText(fields["email"]);
  const kind: unknown = fields["kind"];
  switch (kind) {
    case "signed_out":
      return { kind };
    case "verify_code":
      return { kind, email };
    case "complete_email":
    case "confirm_link": {
      const identity: Identity | undefined = identities[0];
      if (identity === undefined) {
        throw new AuthRequestError("unexpected");
      }
      return { kind, email, identity };
    }
    case "signed_in":
      return { kind, email, identities, hasPassword: fields["has_password"] === true };
    default:
      throw new AuthRequestError("unexpected");
  }
}

function parseProvider(value: unknown): Provider {
  const fields: Fields = parseFields(value);
  return { id: parseText(fields["provider_id"]), name: parseText(fields["name"]) };
}

function parseIdentity(value: unknown): Identity {
  const fields: Fields = parseFields(value);
  return { providerId: parseText(fields["provider_id"]), label: parseText(fields["label"]) };
}

function parseFields(value: unknown): Fields {
  if (typeof value !== "object" || value === null) {
    throw new AuthRequestError("unexpected");
  }
  return Object.fromEntries(Object.entries(value));
}

function parseList(value: unknown): readonly unknown[] {
  if (!Array.isArray(value)) {
    throw new AuthRequestError("unexpected");
  }
  return value;
}

function parseText(value: unknown): string {
  if (typeof value !== "string") {
    throw new AuthRequestError("unexpected");
  }
  return value;
}

function parseNumber(value: unknown): number {
  if (typeof value !== "number") {
    throw new AuthRequestError("unexpected");
  }
  return value;
}
