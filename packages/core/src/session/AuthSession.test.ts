import assert from "node:assert/strict";
import { afterEach, beforeEach, describe, it, mock } from "node:test";

import { AuthClient } from "../api/AuthClient.js";
import { AuthSession } from "./AuthSession.js";
import type { ReadyAuthSnapshot } from "./AuthSnapshot.js";

const signedOut = { kind: "signed_out", providers: [], min_password_length: 12, email: "", identities: [], has_password: false };
const signedIn = { ...signedOut, kind: "signed_in", email: "a@example.com", has_password: true };

let answers: Response[] = [];
let opened: string[] = [];
let session: AuthSession;

function ready(): ReadyAuthSnapshot {
  const snapshot = session.getSnapshot();
  assert.equal(snapshot.phase, "ready");
  return snapshot;
}

describe("AuthSession", () => {
  beforeEach(async () => {
    answers = [Response.json(signedOut)];
    opened = [];
    mock.method(globalThis, "fetch", () => {
      const answer: Response | undefined = answers.shift();
      return answer === undefined ? Promise.reject(new TypeError("no connection")) : Promise.resolve(answer);
    });
    session = new AuthSession(new AuthClient("/api/auth"), (url) => opened.push(url));
    await session.load();
  });

  afterEach(() => mock.restoreAll());

  it("signs in, ignoring a second request meanwhile", async () => {
    answers = [Response.json(signedIn)];
    const first: Promise<void> = session.signIn("a@example.com", "password");
    assert.equal(ready().isBusy, true);
    await session.signIn("a@example.com", "password");
    await first;
    assert.equal(ready().status.kind, "signed_in");
    assert.equal(ready().isBusy, false);
  });

  it("stays on the screen when refused", async () => {
    session.show({ kind: "sign_up" });
    answers = [Response.json({ error: "invalid_email" }, { status: 400 })];
    await session.signUp("a", "password");
    assert.equal(ready().error, "invalid_email");
    assert.equal(ready().view.kind, "sign_up");
  });

  it("tells a server out of reach from a refusal", async () => {
    await session.signIn("a@example.com", "password");
    assert.equal(ready().error, "unreachable");
    answers = [new Response("<h1>Bad gateway</h1>", { status: 502, headers: { "Content-Type": "text/html" } })];
    await session.signIn("a@example.com", "password");
    assert.equal(ready().error, "unreachable");
  });

  it("reads the status again once the server forgot the sign-up", async () => {
    answers = [Response.json({ error: "pending_expired" }, { status: 400 }), Response.json(signedOut)];
    await session.verifyCode("123456");
    assert.equal(ready().status.kind, "signed_out");
    assert.equal(ready().error, "pending_expired");
  });

  it("opens the reset screen from the link, and signing in after it", async () => {
    answers = [Response.json(signedOut), Response.json(signedOut)];
    await session.load({ resetToken: "token", error: undefined });
    assert.deepEqual(ready().view, { kind: "reset_password", token: "token" });
    await session.resetPassword("token", "new password");
    assert.equal(ready().view.kind, "home");
    assert.equal(ready().notice, "password_changed");
  });

  it("keeps what the address held when loading again before the answer, or after a failure", async () => {
    await session.load({ resetToken: "token", error: undefined });
    assert.equal(session.getSnapshot().phase, "failed");
    answers = [Response.json(signedOut), Response.json(signedOut)];
    await Promise.all([session.load(), session.load()]);
    assert.equal(ready().view.kind, "reset_password");
  });

  it("goes to the external service and stays busy", async () => {
    answers = [Response.json({ authorization_url: "https://provider.example/" })];
    await session.openProvider("google");
    assert.deepEqual(opened, ["https://provider.example/"]);
    assert.equal(ready().isBusy, true);
  });

  it("reports a failed start, which loading again repairs", async () => {
    await session.load();
    assert.deepEqual(session.getSnapshot(), { phase: "failed", error: "unreachable" });
    answers = [Response.json(signedOut)];
    await session.load();
    assert.equal(ready().status.kind, "signed_out");
  });
});
