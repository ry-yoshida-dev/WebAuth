import { useEffect, useState } from "react";

import { AuthClient, AuthSession, parseReturnFragment, type ReturnFragment } from "@web-auth/core";

/**
 * Follow the sign-in of this browser while mounted.
 *
 * @param apiUrl - Path of the server's routes, on the origin of the page.
 * @returns The session, for `AuthScreen` and `useAuthSnapshot`. A changed path is ignored; mount again instead.
 */
export function useAuthSession(apiUrl = "/api/auth"): AuthSession {
  const [session] = useState(() => new AuthSession(new AuthClient(apiUrl), (url) => window.location.assign(url)));

  useEffect(() => {
    const open = (): void => {
      void session.load(takeReturnFragment());
    };
    // Going back from the page of an external service brings this one back as it was left: busy.
    const reopen = (event: PageTransitionEvent): void => {
      if (event.persisted) {
        open();
      }
    };
    // A reset link opened in the tab already showing the page changes only the fragment.
    const follow = (): void => {
      if (parseReturnFragment(window.location.hash) !== undefined) {
        open();
      }
    };
    open();
    window.addEventListener("pageshow", reopen);
    window.addEventListener("hashchange", follow);
    return () => {
      window.removeEventListener("pageshow", reopen);
      window.removeEventListener("hashchange", follow);
    };
  }, [session]);

  return session;
}

/** Take the fragment out of the address, so that a reset token stays out of the history and copied links. */
function takeReturnFragment(): ReturnFragment | undefined {
  const returned: ReturnFragment | undefined = parseReturnFragment(window.location.hash);
  if (returned !== undefined) {
    window.history.replaceState(window.history.state, "", `${window.location.pathname}${window.location.search}`);
  }
  return returned;
}
