/** Style sheet of the screens. An application changes the look by setting the `--web-auth-*` properties on a parent. */
export const styleSheet = `
.web-auth {
  --ink: var(--web-auth-ink, #1d1b19);
  --muted: var(--web-auth-muted, #66605a);
  --edge: var(--web-auth-edge, #d9d4ce);
  --panel: var(--web-auth-panel, #fff);
  --page: var(--web-auth-page, #f3f1ee);
  --accent: var(--web-auth-accent, #0f5c5c);
  --accent-ink: var(--web-auth-accent-ink, #fff);
  --accent-soft: var(--web-auth-accent-soft, #e3efed);
  --error: var(--web-auth-error, #b3261e);
  --error-soft: var(--web-auth-error-soft, #fceeec);
  color-scheme: light;
  box-sizing: border-box;
  min-height: 100%;
  display: grid;
  place-items: center;
  padding: 32px 16px;
  background: var(--page);
  color: var(--ink);
  font: 15px/1.6 var(--web-auth-font, system-ui, "Hiragino Sans", "Noto Sans JP", sans-serif);
}
.web-auth *, .web-auth *::before, .web-auth *::after { box-sizing: border-box; min-width: 0; }
.web-auth :where(button, input) { font: inherit; color: inherit; margin: 0; }
.web-auth :focus-visible { outline: 3px solid color-mix(in srgb, var(--accent) 55%, transparent); outline-offset: 2px; }
.web-auth svg { display: block; width: 20px; height: 20px; flex: none; }
.web-auth p { margin: 0; overflow-wrap: anywhere; }
.web-auth-card {
  width: 100%; max-width: 416px; padding: 28px 32px 32px;
  background: var(--panel); border: 1px solid var(--edge); border-radius: 14px;
}
@media (max-width: 480px) { .web-auth-card { padding: 20px 20px 24px; } }
.web-auth-top { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 32px; }
.web-auth-brand { display: flex; align-items: center; gap: 8px; font-weight: 700; }
.web-auth-languages { display: flex; flex: none; border: 1px solid var(--edge); border-radius: 8px; padding: 2px; }
.web-auth-languages button {
  border: 0; border-radius: 6px; background: none; padding: 4px 8px; font-size: 12px; color: var(--muted); cursor: pointer;
}
.web-auth-languages button[aria-pressed="true"] { background: var(--accent-soft); color: var(--accent); font-weight: 600; }
.web-auth h1 { font-size: 24px; line-height: 1.3; margin: 20px 0 4px; }
.web-auth h1:focus { outline: none; }
.web-auth .web-auth-lead { color: var(--muted); margin-bottom: 20px; }
.web-auth-button {
  display: flex; align-items: center; justify-content: center; gap: 10px;
  width: 100%; min-height: 46px; padding: 8px 14px;
  border: 1px solid var(--edge); border-radius: 9px; background: var(--panel); font-weight: 600; cursor: pointer;
}
.web-auth-button:hover:enabled { background: color-mix(in srgb, var(--ink) 4%, var(--panel)); }
.web-auth-button:disabled { opacity: 0.5; cursor: default; }
.web-auth .web-auth-main { background: var(--accent); border-color: var(--accent); color: var(--accent-ink); }
.web-auth .web-auth-main:hover:enabled { background: color-mix(in srgb, #000 18%, var(--accent)); }
.web-auth-providers { display: grid; gap: 10px; }
.web-auth-providers.web-auth-many { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.web-auth-provider-icon { flex: none; width: 20px; height: 20px; }
.web-auth-initial {
  display: grid; place-items: center; width: 20px; height: 20px; border-radius: 6px;
  background: var(--accent-soft); color: var(--accent); font-size: 12px; line-height: 1; font-weight: 700;
}
.web-auth-or { display: flex; align-items: center; gap: 12px; margin: 18px 0; color: var(--muted); font-size: 13px; }
.web-auth-or::before, .web-auth-or::after { content: ""; flex: 1; height: 1px; background: var(--edge); }
.web-auth-label { display: flex; justify-content: space-between; gap: 12px; margin-bottom: 4px; font-size: 14px; }
.web-auth-label label { font-weight: 600; }
.web-auth-input { position: relative; }
.web-auth-input input {
  width: 100%; height: 46px; padding: 0 12px; font-size: 16px;
  border: 1px solid #948d85; border-radius: 9px; background: var(--panel);
}
.web-auth-input input[aria-invalid="true"] { border-color: var(--error); }
.web-auth-input .web-auth-password { padding-right: 48px; }
.web-auth-input .web-auth-code { text-align: center; font-size: 22px; letter-spacing: 0.4em; padding-left: calc(12px + 0.4em); }
.web-auth-reveal {
  position: absolute; right: 2px; top: 2px; width: 42px; height: 42px;
  display: grid; place-items: center; border: 0; background: none; color: var(--muted); cursor: pointer;
}
.web-auth .web-auth-reveal { color: var(--muted); }
.web-auth .web-auth-hint { min-height: 22px; margin: 2px 0 4px; font-size: 13px; color: var(--muted); }
.web-auth .web-auth-error-text { color: var(--error); }
.web-auth .web-auth-link, .web-auth a {
  border: 0; padding: 0; background: none; color: var(--accent); font-weight: 600; cursor: pointer;
  text-decoration: underline; text-underline-offset: 3px;
}
.web-auth .web-auth-link:disabled { opacity: 0.5; cursor: default; }
.web-auth .web-auth-foot { margin-top: 20px; text-align: center; font-size: 14px; color: var(--muted); }
.web-auth .web-auth-small { margin-top: 14px; font-size: 13px; color: var(--muted); }
.web-auth-banner {
  display: flex; gap: 10px; margin-bottom: 16px; padding: 10px 12px; border-radius: 9px; font-size: 14px;
}
.web-auth-banner.web-auth-error { background: var(--error-soft); color: var(--error); }
.web-auth-banner.web-auth-success, .web-auth-info { background: var(--accent-soft); color: var(--accent); }
.web-auth-info {
  display: flex; align-items: center; gap: 10px; margin-bottom: 18px; padding: 12px; border-radius: 9px; color: var(--ink);
}
.web-auth-row { display: flex; align-items: center; gap: 12px; padding: 13px 0; border-top: 1px solid var(--edge); }
.web-auth-row > div { flex: 1; overflow-wrap: anywhere; }
.web-auth-row b, .web-auth-row small { display: block; }
.web-auth-row small { font-size: 13px; color: var(--muted); }
.web-auth .web-auth-row .web-auth-button { width: auto; min-height: 40px; flex: none; font-size: 14px; }
.web-auth-spinner {
  width: 18px; height: 18px; border: 2px solid currentColor; border-right-color: transparent; border-radius: 50%;
  animation: web-auth-turn 0.8s linear infinite;
}
@keyframes web-auth-turn { to { transform: rotate(1turn); } }
@media (prefers-reduced-motion: reduce) { .web-auth-spinner { animation-duration: 4s; } }
.web-auth-failed { margin-top: 24px; }
.web-auth-loading { display: flex; align-items: center; justify-content: center; gap: 10px; min-height: 200px; color: var(--muted); }
`;
