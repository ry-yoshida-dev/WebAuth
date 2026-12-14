import type { ReactElement } from "react";

import { AuthForm } from "./AuthForm.js";
import { LinkButton } from "./LinkButton.js";
import { NewPasswordField } from "./NewPasswordField.js";
import type { ResetPasswordScreenProps } from "./ResetPasswordScreenProps.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";

/** Choosing a new password with the link from the email. */
export function ResetPasswordScreen({ token }: ResetPasswordScreenProps): ReactElement {
  const { session, messages } = useScreen();
  return (
    <ScreenFrame title={messages.resetTitle} lead={messages.resetLead} fieldErrors={["invalid_password_length"]}>
      <AuthForm
        submitLabel={messages.changePassword}
        glyph="check"
        onSubmit={(fields) => session.resetPassword(token, fields.get("new-password") ?? "")}
      >
        <NewPasswordField label={messages.newPassword} />
      </AuthForm>
      <p className="web-auth-foot">
        <LinkButton label={messages.requestAnotherLink} onClick={() => session.show({ kind: "forgot_password" })} />
      </p>
    </ScreenFrame>
  );
}
