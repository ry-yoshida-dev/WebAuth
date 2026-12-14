import assert from "node:assert/strict";
import { describe, it } from "node:test";

import { chooseLanguage } from "./chooseLanguage.js";

describe("chooseLanguage", () => {
  it("takes the first language supported, whatever the region", () => {
    assert.equal(chooseLanguage(["fr-FR", "ja-JP", "en"]), "ja");
    assert.equal(chooseLanguage(["EN-us", "ja"]), "en");
  });

  it("falls back to English", () => {
    assert.equal(chooseLanguage([]), "en");
    assert.equal(chooseLanguage(["java"]), "en");
  });
});
