import type { ReactNode } from "react";

import type { AuthErrorCode } from "@web-auth/core";

export interface ScreenFrameProps {
  readonly title: string;
  readonly lead: string;
  /** Errors the screen shows beside a field instead of at the top. */
  readonly fieldErrors?: readonly AuthErrorCode[] | undefined;
  readonly children: ReactNode;
}
