import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { App } from "./App.js";
import "./app.css";

const container: HTMLElement | null = document.getElementById("root");
if (container === null) {
  throw new DOMException("index.html has no #root element", "NotFoundError");
}
createRoot(container).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
