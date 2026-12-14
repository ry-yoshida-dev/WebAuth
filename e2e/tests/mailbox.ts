import { expect, type Page } from "@playwright/test";

/** Address no other test uses, since the tests share one server. */
export function newAddress(): string {
  return `${crypto.randomUUID()}@example.com`;
}

/** Text of the latest email to an address, waiting for the one after `seen` others. */
export async function readEmail(page: Page, address: string, seen = 0): Promise<string> {
  let body = "";
  await expect(async () => {
    const messages: unknown = await (await page.request.get("/demo/outbox.json")).json();
    const received: readonly string[] = (Array.isArray(messages) ? messages : [])
      .map((message: unknown) => JSON.stringify(message))
      .filter((message) => message.includes(address));
    expect(received.length).toBeGreaterThan(seen);
    body = received[0] ?? "";
  }).toPass();
  return body;
}

/** The code in the latest email to an address. */
export async function readCode(page: Page, address: string, seen = 0): Promise<string> {
  return /\b\d{6}\b/.exec((await readEmail(page, address, seen)).replace(address, ""))?.[0] ?? "";
}
