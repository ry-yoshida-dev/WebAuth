import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const server: string = process.env["WEB_AUTH_SERVER"] ?? "http://127.0.0.1:8767";

export default defineConfig({
  plugins: [react()],
  // The cookies belong to the origin of the page, so the page and the routes have to share it.
  server: { proxy: { "/api": server, "/demo": server } },
});
