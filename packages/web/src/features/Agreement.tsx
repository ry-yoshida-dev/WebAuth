import type { ReactElement } from "react";

import { useScreen } from "./ScreenContext.js";

/** What creating an account agrees to; nothing unless the application gives a document. */
export function Agreement(): ReactElement | null {
  const { messages, termsUrl, privacyUrl } = useScreen();
  if (termsUrl === undefined && privacyUrl === undefined) {
    return null;
  }
  return (
    <p className="web-auth-small">
      {messages.agreement.before}{" "}
      {termsUrl !== undefined && (
        <a href={termsUrl} target="_blank" rel="noreferrer">
          {messages.terms}
        </a>
      )}
      {termsUrl !== undefined && privacyUrl !== undefined && ` ${messages.agreement.between} `}
      {privacyUrl !== undefined && (
        <a href={privacyUrl} target="_blank" rel="noreferrer">
          {messages.privacy}
        </a>
      )}
      {messages.agreement.after}
    </p>
  );
}
