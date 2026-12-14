import type { AuthClient } from "../api/AuthClient.js";
import type { AuthErrorCode } from "../api/AuthErrorCode.js";
import { AuthRequestError } from "../api/AuthRequestError.js";
import type { StatusAnswer } from "../api/StatusAnswer.js";
import type { AuthNotice } from "./AuthNotice.js";
import type { AuthSnapshot } from "./AuthSnapshot.js";
import type { AuthView } from "./AuthView.js";
import type { ReturnFragment } from "./ReturnFragment.js";

const HOME: AuthView = { kind: "home" };

/** State of the sign-in, and everything the user can do about it. Independent of how it is shown. */
export class AuthSession {
  readonly #client: AuthClient;
  readonly #navigate: (url: string) => void;
  readonly #listeners = new Set<() => void>();
  #snapshot: AuthSnapshot = { phase: "loading" };
  #returned: ReturnFragment | undefined;
  /** Number of the latest load, the only one whose answer counts. */
  #lastLoad = 0;

  /**
   * @param client - Calls the server.
   * @param navigate - Opens the page of an external service in place of this one.
   */
  constructor(client: AuthClient, navigate: (url: string) => void) {
    this.#client = client;
    this.#navigate = navigate;
  }

  /** State at this moment; the same object until something changes. */
  readonly getSnapshot = (): AuthSnapshot => this.#snapshot;

  /**
   * Be told about changes.
   *
   * @param listener - Called after each change.
   * @returns Function that stops it.
   */
  readonly subscribe = (listener: () => void): (() => void) => {
    this.#listeners.add(listener);
    return () => this.#listeners.delete(listener);
  };

  /** Choose the language of the emails, such as `ja`. */
  setLanguage(language: string): void {
    this.#client.language = language;
  }

  /**
   * Read the status from the server, at the start and whenever it may have changed elsewhere.
   *
   * @param returned - What the page's address held, when coming back from an email or an external service. Kept until a
   *   load succeeds, since the address holds it only once.
   */
  async load(returned?: ReturnFragment): Promise<void> {
    this.#returned = returned ?? this.#returned;
    this.#lastLoad += 1;
    const thisLoad: number = this.#lastLoad;
    try {
      const answer: StatusAnswer = await this.#client.readStatus();
      if (thisLoad === this.#lastLoad) {
        const token: string | undefined = this.#returned?.resetToken;
        const error: AuthErrorCode | undefined = this.#returned?.error;
        this.#returned = undefined;
        this.#show(answer, token === undefined ? HOME : { kind: "reset_password", token }, error);
      }
    } catch (error: unknown) {
      const code: AuthErrorCode = codeOf(error);
      if (thisLoad === this.#lastLoad) {
        this.#set({ phase: "failed", error: code });
      }
    }
  }

  /** Open a screen that the server does not need to know about. */
  show(view: AuthView): void {
    if (this.#snapshot.phase === "ready" && !this.#snapshot.isBusy) {
      this.#set({ ...this.#snapshot, view, error: undefined, notice: undefined });
    }
  }

  signIn(email: string, password: string): Promise<void> {
    return this.#change(() => this.#client.signIn(email, password));
  }

  signUp(email: string, password: string): Promise<void> {
    return this.#change(() => this.#client.signUp(email, password));
  }

  signOut(): Promise<void> {
    return this.#change(() => this.#client.signOut());
  }

  /** Give the address an external service did not. */
  completeEmail(email: string): Promise<void> {
    return this.#change(() => this.#client.completeEmail(email));
  }

  /** Have a code sent: again, or in place of the password when linking an external account. */
  sendCode(): Promise<void> {
    return this.#change(() => this.#client.sendCode(), "code_sent");
  }

  verifyCode(code: string): Promise<void> {
    return this.#change(() => this.#client.verifyCode(code));
  }

  /** Link the external account to the registered user, proven by the password. */
  confirmLink(password: string): Promise<void> {
    return this.#change(() => this.#client.confirmLink(password));
  }

  /** Give up the sign-up in progress. */
  cancelPending(): Promise<void> {
    return this.#change(() => this.#client.cancelPending());
  }

  /** Have a link for choosing a new password sent. */
  requestReset(email: string): Promise<void> {
    return this.#run(async () => {
      await this.#client.requestReset(email);
      this.#finish({ kind: "reset_sent", email });
    });
  }

  resetPassword(token: string, password: string): Promise<void> {
    return this.#change(() => this.#client.resetPassword(token, password), "password_changed");
  }

  changePassword(currentPassword: string, newPassword: string): Promise<void> {
    return this.#change(() => this.#client.changePassword(currentPassword, newPassword), "password_changed");
  }

  /** Go to an external service: to sign in with it, or to link it when signed in. */
  openProvider(providerId: string): Promise<void> {
    // Stays busy, because the page is about to be replaced.
    return this.#run(async () => this.#navigate(await this.#client.authorize(providerId)));
  }

  unlink(providerId: string): Promise<void> {
    return this.#change(() => this.#client.unlink(providerId));
  }

  #change(request: () => Promise<StatusAnswer>, notice?: AuthNotice): Promise<void> {
    return this.#run(async () => this.#show(await request(), HOME, undefined, notice));
  }

  async #run(action: () => Promise<void>): Promise<void> {
    if (this.#snapshot.phase !== "ready" || this.#snapshot.isBusy) {
      return;
    }
    this.#set({ ...this.#snapshot, isBusy: true, error: undefined, notice: undefined });
    try {
      await action();
    } catch (error: unknown) {
      await this.#fail(codeOf(error));
    }
  }

  async #fail(code: AuthErrorCode): Promise<void> {
    // The server has forgotten what the screen is about, so the screen has to follow.
    if (code === "pending_expired" || code === "not_signed_in") {
      await this.load({ resetToken: undefined, error: code });
    } else if (this.#snapshot.phase === "ready") {
      this.#set({ ...this.#snapshot, isBusy: false, error: code });
    }
  }

  #finish(view: AuthView): void {
    if (this.#snapshot.phase === "ready") {
      this.#set({ ...this.#snapshot, view, isBusy: false });
    }
  }

  #show(answer: StatusAnswer, view: AuthView, error?: AuthErrorCode, notice?: AuthNotice): void {
    this.#set({ phase: "ready", ...answer, view, isBusy: false, error, notice });
  }

  #set(snapshot: AuthSnapshot): void {
    this.#snapshot = snapshot;
    for (const listener of this.#listeners) {
      listener();
    }
  }
}

function codeOf(error: unknown): AuthErrorCode {
  if (error instanceof AuthRequestError) {
    return error.code;
  }
  throw error;
}
