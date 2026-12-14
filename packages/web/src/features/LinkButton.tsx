import type { ReactElement } from "react";

import type { LinkButtonProps } from "./LinkButtonProps.js";
import { useScreen } from "./ScreenContext.js";

/** Secondary action looking like a link. */
export function LinkButton({ label, onClick }: LinkButtonProps): ReactElement {
  return (
    <button type="button" className="web-auth-link" onClick={onClick} disabled={useScreen().snapshot.isBusy}>
      {label}
    </button>
  );
}
