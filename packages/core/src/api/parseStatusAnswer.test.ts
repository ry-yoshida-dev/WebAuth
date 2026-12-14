import assert from "node:assert/strict";
import { describe, it } from "node:test";

import { AuthRequestError } from "./AuthRequestError.js";
import { parseStatusAnswer } from "./parseStatusAnswer.js";

const answer = {
  kind: "signed_out",
  providers: [{ provider_id: "google", name: "Google" }],
  min_password_length: 12,
  email: "",
  identities: [],
  has_password: false,
};

describe("parseStatusAnswer", () => {
  it("reads the status and the settings", () => {
    assert.deepEqual(parseStatusAnswer(answer), {
      status: { kind: "signed_out" },
      config: { providers: [{ id: "google", name: "Google" }], minPasswordLength: 12 },
    });
  });

  it("reads the user signed in", () => {
    const identities = [{ provider_id: "x", label: "@a" }];
    assert.deepEqual(parseStatusAnswer({ ...answer, kind: "signed_in", email: "a@example.com", identities }).status, {
      kind: "signed_in",
      email: "a@example.com",
      identities: [{ providerId: "x", label: "@a" }],
      hasPassword: false,
    });
  });

  it("refuses anything else", () => {
    for (const value of [null, "text", {}, { ...answer, kind: "other" }, { ...answer, kind: "confirm_link" }, { ...answer, email: 1 }]) {
      assert.throws(() => parseStatusAnswer(value), AuthRequestError);
    }
  });
});
