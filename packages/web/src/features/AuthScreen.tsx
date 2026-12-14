import { useEffect, type ReactElement } from "react";

import { Banner } from "@/components/Banner.js";
import { Glyph } from "@/components/Glyph.js";
import { LanguageSwitch } from "@/components/LanguageSwitch.js";
import { providerIcons as standardIcons } from "@/components/providerIcons.js";
import { useAuthSnapshot } from "@/behaviors/useAuthSnapshot.js";
import { useLanguage } from "@/behaviors/useLanguage.js";
import type { Language } from "@/domain/Language.js";
import { messagesOf } from "@/domain/messagesOf.js";
import type { Messages } from "@/domain/Messages.js";
import { styleSheet } from "@/theme/styleSheet.js";

import type { AuthScreenProps } from "./AuthScreenProps.js";
import { CurrentScreen } from "./CurrentScreen.js";
import { ScreenContext } from "./ScreenContext.js";

/** Every screen from signing in to managing the ways to sign in, following the session. */
export function AuthScreen({
  session,
  brand,
  termsUrl,
  privacyUrl,
  language: givenLanguage,
  onLanguageChange,
  messages: overrides,
  providerIcons,
}: AuthScreenProps): ReactElement {
  const snapshot = useAuthSnapshot(session);
  const [ownLanguage, setOwnLanguage] = useLanguage();
  const language: Language = givenLanguage ?? ownLanguage;
  const messages: Messages = messagesOf(language, overrides);
  const changeLanguage = givenLanguage === undefined ? setOwnLanguage : onLanguageChange;

  useEffect(() => session.setLanguage(language), [session, language]);

  return (
    <div className="web-auth" lang={language}>
      <style href="web-auth" precedence="default">
        {styleSheet}
      </style>
      <main className="web-auth-card">
        <div className="web-auth-top">
          <div className="web-auth-brand">{brand}</div>
          {changeLanguage && <LanguageSwitch label={messages.language} language={language} onChange={changeLanguage} />}
        </div>
        {snapshot.phase === "loading" && (
          <div className="web-auth-loading" role="status">
            <span className="web-auth-spinner" />
            {messages.loading}
          </div>
        )}
        {snapshot.phase === "failed" && (
          <div className="web-auth-failed">
            <Banner kind="error">{messages.errors[snapshot.error]}</Banner>
            <button type="button" className="web-auth-button" onClick={() => void session.load()}>
              <Glyph name="retry" />
              {messages.retry}
            </button>
          </div>
        )}
        {snapshot.phase === "ready" && (
          <ScreenContext value={{ session, snapshot, messages, icons: { ...standardIcons, ...providerIcons }, termsUrl, privacyUrl }}>
            <CurrentScreen />
          </ScreenContext>
        )}
      </main>
    </div>
  );
}
