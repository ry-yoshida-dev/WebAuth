import { defineConfig, devices } from "@playwright/test";

const PAGE_PORT = 5175;
const SERVER_PORT = 8768;
const PAGE_URL = `http://localhost:${PAGE_PORT}`;
const isCi: boolean = process.env["CI"] !== undefined;

export default defineConfig({
  testDir: "tests",
  testMatch: "**/*.spec.ts",
  forbidOnly: isCi,
  reporter: isCi ? [["list"], ["html", { open: "never" }]] : "list",
  use: { baseURL: PAGE_URL, trace: "retain-on-failure" },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    { name: "mobile", use: { ...devices["Pixel 7"] } },
  ],
  webServer: [
    {
      command: `uv run python examples/serve_example.py --app-url ${PAGE_URL}/ --port ${SERVER_PORT}`,
      cwd: "../servers/python",
      url: `http://127.0.0.1:${SERVER_PORT}/api/auth/status`,
      reuseExistingServer: !isCi,
    },
    {
      command: `npm run dev -- --port ${PAGE_PORT} --strictPort`,
      cwd: "../examples/web",
      url: PAGE_URL,
      reuseExistingServer: !isCi,
      env: { WEB_AUTH_SERVER: `http://127.0.0.1:${SERVER_PORT}` },
    },
  ],
});
