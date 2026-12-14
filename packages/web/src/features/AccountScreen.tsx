import type { ReactElement } from "react";

import { Glyph } from "@/components/Glyph.js";
import { ProviderIcon } from "@/components/ProviderIcon.js";
import { signInMethodsOf, type SignInMethod } from "@/domain/SignInMethod.js";

import type { AccountScreenProps } from "./AccountScreenProps.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";

/** Managing the ways to sign in. */
export function AccountScreen({ status }: AccountScreenProps): ReactElement {
  const { session, snapshot, messages, icons } = useScreen();
  const methods: readonly SignInMethod[] = signInMethodsOf(status, snapshot.config);
  const isOnlyMethodLinked: boolean = methods.some((method) => method.label !== undefined && !method.canUnlink);
  // Without a password there is none to ask for, so the user proves to own the mailbox instead.
  const changePassword = (): void => {
    if (status.hasPassword) {
      session.show({ kind: "change_password" });
    } else {
      void session.requestReset(status.email);
    }
  };
  return (
    <ScreenFrame title={messages.accountTitle} lead={status.email}>
      {methods.map((method) => (
        <div key={method.providerId} className="web-auth-row">
          <ProviderIcon icon={icons[method.providerId]} name={method.name} />
          <div>
            <b>{method.name}</b>
            <small>{method.label ?? messages.notLinked}</small>
          </div>
          {method.label === undefined ? (
            <button
              type="button"
              className="web-auth-button"
              aria-label={`${messages.linkProvider}: ${method.name}`}
              onClick={() => void session.openProvider(method.providerId)}
              disabled={snapshot.isBusy}
            >
              <Glyph name="link" />
              {messages.linkProvider}
            </button>
          ) : (
            <button
              type="button"
              className="web-auth-button"
              aria-label={`${messages.unlinkProvider}: ${method.name}`}
              onClick={() => void session.unlink(method.providerId)}
              disabled={snapshot.isBusy || !method.canUnlink}
            >
              <Glyph name="unlink" />
              {messages.unlinkProvider}
            </button>
          )}
        </div>
      ))}
      <div className="web-auth-row">
        <Glyph name="key" />
        <div>
          <b>{messages.password}</b>
          <small>{status.hasPassword ? messages.passwordSet : messages.passwordNotSet}</small>
        </div>
        <button
          type="button"
          className="web-auth-button"
          aria-label={`${status.hasPassword ? messages.change : messages.setPassword}: ${messages.password}`}
          onClick={changePassword}
          disabled={snapshot.isBusy}
        >
          <Glyph name="enter" />
          {status.hasPassword ? messages.change : messages.setPassword}
        </button>
      </div>
      <p className="web-auth-hint">{isOnlyMethodLinked && messages.lastMethodHint}</p>
      <button type="button" className="web-auth-button" onClick={() => void session.signOut()} disabled={snapshot.isBusy}>
        <Glyph name="signOut" />
        {messages.signOut}
      </button>
    </ScreenFrame>
  );
}
