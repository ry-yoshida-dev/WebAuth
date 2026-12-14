import type { ReactElement } from "react";

import { AuthForm } from "./AuthForm.js";
import { CurrentPasswordField } from "./CurrentPasswordField.js";
import { LinkButton } from "./LinkButton.js";
import { NewPasswordField } from "./NewPasswordField.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";

/** Changing the password while signed in. */
export function ChangePasswordScreen(): ReactElement {
  const { session, messages } = useScreen();
  return (
    <ScreenFrame
      title={messages.changePasswordTitle}
      lead={messages.changePasswordLead}
      fieldErrors={["invalid_credentials", "invalid_password_length"]}
    >
      <AuthForm
        submitLabel={messages.changePassword}
        glyph="check"
        onSubmit={(fields) => session.changePassword(fields.get("password") ?? "", fields.get("new-password") ?? "")}
      >
        <CurrentPasswordField label={messages.currentPassword} isErrorShown />
        <NewPasswordField label={messages.newPassword} />
      </AuthForm>
      <p className="web-auth-foot">
        <LinkButton label={messages.backToAccount} onClick={() => session.show({ kind: "home" })} />
      </p>
    </ScreenFrame>
  );
}
