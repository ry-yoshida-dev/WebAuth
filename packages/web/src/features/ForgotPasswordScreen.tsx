import type { ReactElement } from "react";

import { AuthForm } from "./AuthForm.js";
import { EmailField } from "./EmailField.js";
import { LinkButton } from "./LinkButton.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";

/** Asking for a link to choose a new password. */
export function ForgotPasswordScreen(): ReactElement {
  const { session, messages } = useScreen();
  return (
    <ScreenFrame title={messages.resetRequestTitle} lead={messages.resetRequestLead} fieldErrors={["invalid_email"]}>
      <AuthForm submitLabel={messages.sendLink} glyph="mail" onSubmit={(fields) => session.requestReset(fields.get("email") ?? "")}>
        <EmailField />
      </AuthForm>
      <p className="web-auth-foot">
        <LinkButton label={messages.backToSignIn} onClick={() => session.show({ kind: "home" })} />
      </p>
    </ScreenFrame>
  );
}
