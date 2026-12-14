import type { ReactElement } from "react";

import { AuthScreen, useAuthSession, type AuthSession } from "@web-auth/web";

/** The sign-in screens, and a link to the mailbox standing in for the user's. */
export function App(): ReactElement {
  const session: AuthSession = useAuthSession();
  return (
    <>
      <AuthScreen
        session={session}
        brand={
          <>
            <span className="logo" />
            YourApp
          </>
        }
        termsUrl="https://example.com/terms"
        privacyUrl="https://example.com/privacy"
      />
      <a className="mailbox" href="/demo/outbox" target="_blank">
        デモの受信箱 / Demo mailbox
      </a>
    </>
  );
}
