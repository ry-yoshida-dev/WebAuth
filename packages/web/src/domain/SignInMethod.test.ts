import assert from "node:assert/strict";
import { describe, it } from "node:test";

import type { SignedInStatus } from "@web-auth/core";

import { signInMethodsOf } from "./SignInMethod.js";

const config = { providers: [{ id: "google", name: "Google" }], minPasswordLength: 12 };
const status: SignedInStatus = {
  kind: "signed_in",
  email: "a@example.com",
  identities: [{ providerId: "google", label: "a" }],
  hasPassword: false,
};

describe("signInMethodsOf", () => {
  it("keeps the only way to sign in", () => {
    assert.deepEqual(signInMethodsOf(status, config), [{ providerId: "google", name: "Google", label: "a", canUnlink: false }]);
    assert.equal(signInMethodsOf({ ...status, hasPassword: true }, config)[0]?.canUnlink, true);
  });

  it("lists linked services that are no longer offered", () => {
    const identities = [{ providerId: "x", label: "@a" }];
    const methods = signInMethodsOf({ ...status, identities }, config);
    assert.deepEqual(
      methods.map((method) => [method.name, method.label]),
      [
        ["Google", undefined],
        ["x", "@a"],
      ],
    );
  });
});
