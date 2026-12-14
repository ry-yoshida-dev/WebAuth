import type { ReactElement } from "react";

import { Agreement } from "./Agreement.js";
import { AuthForm } from "./AuthForm.js";
import { EmailField } from "./EmailField.js";
import { LinkButton } from "./LinkButton.js";
import { NewPasswordField } from "./NewPasswordField.js";
import { ProviderButtons } from "./ProviderButtons.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";

/** Creating an account. */
export function SignUpScreen(): ReactElement {
  const { session, messages } = useScreen();
  return (
    <ScreenFrame title={messages.signUpTitle} lead={messages.signUpLead} fieldErrors={["invalid_email", "invalid_password_length"]}>
      <ProviderButtons />
      <AuthForm
        submitLabel={messages.createAccount}
        glyph="user"
        onSubmit={(fields) => session.signUp(fields.get("email") ?? "", fields.get("new-password") ?? "")}
      >
        <EmailField />
        <NewPasswordField label={messages.password} />
      </AuthForm>
      <Agreement />
      <p className="web-auth-foot">
        {messages.hasAccount} <LinkButton label={messages.signIn} onClick={() => session.show({ kind: "home" })} />
      </p>
    </ScreenFrame>
  );
}
