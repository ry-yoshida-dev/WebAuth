import { createContext, useContext, type ReactNode } from "react";

import type { AuthSession, ReadyAuthSnapshot } from "@web-auth/core";

import type { Messages } from "@/domain/Messages.js";

/** What every screen works with. */
export interface ScreenContextValue {
  readonly session: AuthSession;
  readonly snapshot: ReadyAuthSnapshot;
  readonly messages: Messages;
  readonly icons: Readonly<Record<string, ReactNode>>;
  readonly termsUrl: string | undefined;
  readonly privacyUrl: string | undefined;
}

export const ScreenContext = createContext<ScreenContextValue | undefined>(undefined);

/**
 * Read what every screen works with.
 *
 * @returns The value given by `AuthScreen`.
 */
export function useScreen(): ScreenContextValue {
  const value: ScreenContextValue | undefined = useContext(ScreenContext);
  if (value === undefined) {
    throw new ReferenceError("The screens can only be used inside AuthScreen");
  }
  return value;
}
