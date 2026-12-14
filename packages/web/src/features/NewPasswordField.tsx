import type { ReactElement } from "react";

import { PasswordField } from "@/components/PasswordField.js";

import type { NewPasswordFieldProps } from "./NewPasswordFieldProps.js";
import { useScreen } from "./ScreenContext.js";

/** Field named `new-password`, telling how long the password must be. */
export function NewPasswordField({ label }: NewPasswordFieldProps): ReactElement {
  const { snapshot, messages } = useScreen();
  const hint: string = messages.passwordHint(snapshot.config.minPasswordLength);
  const isRefused: boolean = snapshot.error === "invalid_password_length";
  return (
    <PasswordField
      label={label}
      name="new-password"
      isNew
      showLabel={messages.showPassword}
      hideLabel={messages.hidePassword}
      hint={hint}
      error={isRefused ? `${messages.errors.invalid_password_length} (${hint})` : undefined}
    />
  );
}
