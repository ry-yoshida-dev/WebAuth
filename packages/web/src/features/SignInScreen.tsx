import type { ReactElement } from "react";

import { AuthForm } from "./AuthForm.js";
import { CurrentPasswordField } from "./CurrentPasswordField.js";
import { EmailField } from "./EmailField.js";
import { LinkButton } from "./LinkButton.js";
import { ProviderButtons } from "./ProviderButtons.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";

/** Signing in. */
export function SignInScreen(): ReactElement {
  const { session, messages } = useScreen();
  return (
    <ScreenFrame title={messages.signInTitle} lead={messages.signInLead} fieldErrors={["invalid_email"]}>
      <ProviderButtons />
      <AuthForm
        submitLabel={messages.signIn}
        glyph="enter"
        onSubmit={(fields) => session.signIn(fields.get("email") ?? "", fields.get("password") ?? "")}
      >
        <EmailField />
        <CurrentPasswordField
          label={messages.password}
          isErrorShown={false}
          action={<LinkButton label={messages.forgotPassword} onClick={() => session.show({ kind: "forgot_password" })} />}
        />
      </AuthForm>
      <p className="web-auth-foot">
        {messages.noAccount} <LinkButton label={messages.createAccount} onClick={() => session.show({ kind: "sign_up" })} />
      </p>
    </ScreenFrame>
  );
}
