import { useSyncExternalStore } from "react";

import type { AuthSession, AuthSnapshot } from "@web-auth/core";

/**
 * Follow the state of a session.
 *
 * @param session - The session.
 * @returns Its state, rendering again whenever it changes.
 */
export function useAuthSnapshot(session: AuthSession): AuthSnapshot {
  return useSyncExternalStore(session.subscribe, session.getSnapshot, session.getSnapshot);
}
