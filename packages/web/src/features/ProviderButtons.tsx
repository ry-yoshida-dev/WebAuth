import type { ReactElement } from "react";

import { ProviderIcon } from "@/components/ProviderIcon.js";

import { useScreen } from "./ScreenContext.js";

/** Above this number, the buttons stand in two columns and show only the names. */
const MAX_FULL_WIDTH = 4;

/** Buttons for signing in with the external services, and the line parting them from the form; nothing without any. */
export function ProviderButtons(): ReactElement | null {
  const { session, snapshot, messages, icons } = useScreen();
  const { providers } = snapshot.config;
  if (providers.length === 0) {
    return null;
  }
  const isMany: boolean = providers.length > MAX_FULL_WIDTH;
  return (
    <>
      <div className={isMany ? "web-auth-providers web-auth-many" : "web-auth-providers"}>
        {providers.map((provider) => (
          <button
            key={provider.id}
            type="button"
            className="web-auth-button"
            onClick={() => void session.openProvider(provider.id)}
            disabled={snapshot.isBusy}
            aria-label={messages.continueWith(provider.name)}
          >
            <ProviderIcon icon={icons[provider.id]} name={provider.name} />
            {isMany ? provider.name : messages.continueWith(provider.name)}
          </button>
        ))}
      </div>
      <div className="web-auth-or">{messages.or}</div>
    </>
  );
}
