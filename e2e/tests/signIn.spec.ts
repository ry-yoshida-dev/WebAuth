import { expect, test, type Page } from "@playwright/test";

import { newAddress, readCode, readEmail } from "./mailbox.js";

const PASSWORD = "correct horse battery";

test.use({ locale: "en-US" });

async function signUp(page: Page, address: string): Promise<void> {
  await page.goto("/");
  await page.getByRole("button", { name: "Create an account" }).click();
  await page.getByLabel("Email").fill(address);
  await page.getByRole("textbox", { name: "Password" }).fill(PASSWORD);
  await page.getByRole("button", { name: "Create an account" }).click();
  await page.getByLabel("Code").fill(await readCode(page, address));
  await page.getByRole("button", { name: "Verify" }).click();
  await expect(page.getByRole("heading", { name: "Ways to sign in" })).toBeVisible();
}

async function allow(page: Page, provider: string, address: string, isShared: boolean): Promise<void> {
  await page.getByRole("button", { name: `Continue with ${provider}` }).click();
  await page.getByRole("textbox", { name: "Address registered at" }).fill(address);
  await page.getByRole("checkbox").setChecked(isShared);
  await page.getByRole("button", { name: "許可 / Allow" }).click();
}

test("signs up with an email address, out, and in again", async ({ page }) => {
  const address: string = newAddress();
  await signUp(page, address);
  await page.reload();
  await expect(page.getByText(address)).toBeVisible();
  await page.getByRole("button", { name: "Sign out" }).click();
  await page.getByLabel("Email").fill(address);
  await page.getByRole("textbox", { name: "Password" }).fill("wrong");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("alert")).toContainText("does not match");
  await page.getByRole("textbox", { name: "Password" }).fill(PASSWORD);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Ways to sign in" })).toBeVisible();
});

test("switches the screens and the emails to Japanese, and remembers it", async ({ page }) => {
  const address: string = newAddress();
  await page.goto("/");
  await page.getByRole("button", { name: "日本語" }).click();
  await expect(page.getByRole("heading", { name: "ログイン" })).toBeVisible();
  await page.reload();
  await page.getByRole("button", { name: "アカウントを作成" }).click();
  await page.getByLabel("メールアドレス").fill("wrong");
  await page.getByRole("textbox", { name: "パスワード" }).fill(PASSWORD);
  await page.getByRole("button", { name: "アカウントを作成" }).click();
  await expect(page.getByText("メールアドレスの形式が正しくありません")).toBeVisible();
  await page.getByLabel("メールアドレス").fill(address);
  await page.getByRole("button", { name: "アカウントを作成" }).click();
  await expect(page.getByRole("heading", { name: "メールを確認してください" })).toBeVisible();
  expect(await readEmail(page, address)).toContain("確認コード");
});

test("registers at once with an external account sharing a verified address", async ({ page }) => {
  await page.goto("/");
  await allow(page, "Google", newAddress(), true);
  await expect(page.getByRole("heading", { name: "Ways to sign in" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Unlink: Google" })).toBeDisabled();
});

test("asks for the address an external account does not share", async ({ page }) => {
  const address: string = newAddress();
  await page.goto("/");
  await allow(page, "X", address, false);
  await expect(page.getByText("X did not share an email address")).toBeVisible();
  await page.getByLabel("Email").fill(address);
  await page.getByRole("button", { name: "Send the code" }).click();
  await page.getByLabel("Code").fill(await readCode(page, address));
  await page.getByRole("button", { name: "Verify" }).click();
  await expect(page.getByRole("button", { name: "Unlink: X" })).toBeVisible();
});

test("links an external account to the registered user after the password", async ({ page }) => {
  const address: string = newAddress();
  await signUp(page, address);
  await page.getByRole("button", { name: "Sign out" }).click();
  await allow(page, "Facebook", address, true);
  await expect(page.getByRole("heading", { name: "You already have an account" })).toBeVisible();
  await page.getByRole("textbox", { name: "Current password" }).fill(PASSWORD);
  await page.getByRole("button", { name: "Confirm and link" }).click();
  await page.getByRole("button", { name: "Unlink: Facebook" }).click();
  await expect(page.getByRole("button", { name: "Link: Facebook" })).toBeVisible();
});

test("tells when the user cancelled at the external service", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Continue with Google" }).click();
  await page.getByRole("button", { name: "キャンセル / Cancel" }).click();
  await expect(page.getByRole("alert")).toContainText("You cancelled");
  await expect(page).toHaveURL("/");
});

test("resets the password with the link from the email", async ({ page }) => {
  const address: string = newAddress();
  await signUp(page, address);
  await page.getByRole("button", { name: "Sign out" }).click();
  await page.getByRole("button", { name: "Forgot it?" }).click();
  await page.getByLabel("Email").fill(address);
  await page.getByRole("button", { name: "Send the link" }).click();
  const link: string = /http[^\s\\"]+#reset_token=[\w-]+/.exec(await readEmail(page, address, 1))?.[0] ?? "";
  // The same page is open already, so only the fragment changes.
  await page.goto(link);
  await page.getByRole("textbox", { name: "New password" }).fill("another long password");
  await expect(page).toHaveURL("/");
  await page.getByRole("button", { name: "Change password" }).click();
  await expect(page.getByRole("status")).toContainText("has been changed");
});

test("never scrolls sideways", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 640 });
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(320);
});
