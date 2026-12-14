import type { ReactElement } from "react";

import { Field } from "@/components/Field.js";

import { AuthForm } from "./AuthForm.js";
import { LinkButton } from "./LinkButton.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";
import type { VerifyCodeScreenProps } from "./VerifyCodeScreenProps.js";

/** Entering the code sent by email. */
export function VerifyCodeScreen({ email }: VerifyCodeScreenProps): ReactElement {
  const { session, snapshot, messages } = useScreen();
  return (
    <ScreenFrame title={messages.verifyTitle} lead={messages.verifyLead(email)} fieldErrors={["invalid_code"]}>
      <AuthForm submitLabel={messages.verify} glyph="check" onSubmit={(fields) => session.verifyCode(fields.get("code") ?? "")}>
        <Field
          label={messages.code}
          name="code"
          inputMode="numeric"
          autoComplete="one-time-code"
          maxLength={6}
          className="web-auth-code"
          hint={messages.codeHint}
          error={snapshot.error === "invalid_code" ? messages.errors.invalid_code : undefined}
        />
      </AuthForm>
      <p className="web-auth-foot">
        {messages.codeMissing} <LinkButton label={messages.resendCode} onClick={() => void session.sendCode()} />
      </p>
      <p className="web-auth-foot">
        <LinkButton label={messages.cancel} onClick={() => void session.cancelPending()} />
      </p>
    </ScreenFrame>
  );
}
