import type { ReactElement } from "react";

import type { BannerProps } from "./BannerProps.js";
import { Glyph } from "./Glyph.js";

/** Message about the whole screen, read out when it appears. */
export function Banner({ kind, children }: BannerProps): ReactElement {
  return (
    <div className={`web-auth-banner web-auth-${kind}`} role={kind === "error" ? "alert" : "status"}>
      <Glyph name={kind === "error" ? "warning" : "check"} />
      <span>{children}</span>
    </div>
  );
}
