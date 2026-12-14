import assert from "node:assert/strict";
import { describe, it } from "node:test";

import { parseReturnFragment } from "./ReturnFragment.js";

describe("parseReturnFragment", () => {
  it("reads a reset link", () => {
    assert.deepEqual(parseReturnFragment("#reset_token=a-b_c"), { resetToken: "a-b_c", error: undefined });
  });

  it("reads a refusal, keeping unknown ones apart", () => {
    assert.equal(parseReturnFragment("#auth_error=provider_cancelled")?.error, "provider_cancelled");
    assert.equal(parseReturnFragment("#auth_error=<b>")?.error, "unexpected");
  });

  it("leaves other fragments to the application", () => {
    assert.equal(parseReturnFragment(""), undefined);
    assert.equal(parseReturnFragment("#section-2"), undefined);
  });
});
