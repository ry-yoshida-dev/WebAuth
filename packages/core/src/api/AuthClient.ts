import { parseAuthErrorCode } from "./AuthErrorCode.js";
import { AuthRequestError } from "./AuthRequestError.js";
import { parseStatusAnswer } from "./parseStatusAnswer.js";
import type { StatusAnswer } from "./StatusAnswer.js";

type Body = Readonly<Record<string, string>>;

/** Calls the routes of the server. Every method throws an {@link AuthRequestError} when it does not work. */
export class AuthClient {
  /** Language the server writes emails in, such as `ja`. */
  language = "en";

  readonly #baseUrl: string;

  /**
   * @param baseUrl - Path of the routes, on the origin of the page since the cookies belong to it.
   */
  constructor(baseUrl: string) {
    this.#baseUrl = baseUrl;
  }

  readStatus(): Promise<StatusAnswer> {
    return this.#change("GET", "status");
  }

  signUp(email: string, password: string): Promise<StatusAnswer> {
    return this.#change("POST", "sign-up", { email, password });
  }

  signIn(email: string, password: string): Promise<StatusAnswer> {
    return this.#change("POST", "sign-in", { email, password });
  }

  signOut(): Promise<StatusAnswer> {
    return this.#change("POST", "sign-out");
  }

  /** Give the address an external service did not, and have a code sent to it. */
  completeEmail(email: string): Promise<StatusAnswer> {
    return this.#change("POST", "pending/email", { email });
  }

  sendCode(): Promise<StatusAnswer> {
    return this.#change("POST", "pending/send-code");
  }

  verifyCode(code: string): Promise<StatusAnswer> {
    return this.#change("POST", "pending/code", { code });
  }

  /** Link the external account to the registered user, proven by the password. */
  confirmLink(password: string): Promise<StatusAnswer> {
    return this.#change("POST", "pending/link", { password });
  }

  cancelPending(): Promise<StatusAnswer> {
    return this.#change("DELETE", "pending");
  }

  async requestReset(email: string): Promise<void> {
    await this.#send("POST", "password/forgot", { email });
  }

  resetPassword(token: string, password: string): Promise<StatusAnswer> {
    return this.#change("POST", "password/reset", { token, password });
  }

  changePassword(currentPassword: string, newPassword: string): Promise<StatusAnswer> {
    return this.#change("POST", "password/change", { current_password: currentPassword, new_password: newPassword });
  }

  /** Ask for the address of the page where an external service asks the user for permission. */
  async authorize(providerId: string): Promise<string> {
    const answer: unknown = await readJson(await this.#send("POST", `providers/${encodeURIComponent(providerId)}/authorize`));
    if (typeof answer === "object" && answer !== null && "authorization_url" in answer && typeof answer.authorization_url === "string") {
      return answer.authorization_url;
    }
    throw new AuthRequestError("unexpected");
  }

  unlink(providerId: string): Promise<StatusAnswer> {
    return this.#change("DELETE", `providers/${encodeURIComponent(providerId)}`);
  }

  async #change(method: string, path: string, body?: Body): Promise<StatusAnswer> {
    return parseStatusAnswer(await readJson(await this.#send(method, path, body)));
  }

  async #send(method: string, path: string, body?: Body): Promise<Response> {
    let response: Response;
    try {
      response = await fetch(`${this.#baseUrl}/${path}`, {
        method,
        credentials: "same-origin",
        headers: { "Accept-Language": this.language, ...(body && { "Content-Type": "application/json" }) },
        ...(body && { body: JSON.stringify(body) }),
      });
    } catch (error: unknown) {
      throw new AuthRequestError("unreachable", { cause: error });
    }
    if (!response.ok) {
      // A proxy in front of a stopped server answers with a page of its own.
      const isGatewayError: boolean = response.headers.get("Content-Type")?.startsWith("application/json") !== true;
      throw new AuthRequestError(isGatewayError ? "unreachable" : parseAuthErrorCode(errorOf(await readJson(response))));
    }
    return response;
  }
}

async function readJson(response: Response): Promise<unknown> {
  try {
    const value: unknown = await response.json();
    return value;
  } catch (error: unknown) {
    throw new AuthRequestError("unexpected", { cause: error });
  }
}

function errorOf(value: unknown): unknown {
  return typeof value === "object" && value !== null && "error" in value ? value.error : undefined;
}
