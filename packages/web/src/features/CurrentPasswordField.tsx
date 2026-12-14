import type { ReactElement } from "react";

import { PasswordField } from "@/components/PasswordField.js";

import type { CurrentPasswordFieldProps } from "./CurrentPasswordFieldProps.js";
import { useScreen } from "./ScreenContext.js";

/** Field named `password`, for the password in use. */
export function CurrentPasswordField({ label, action, isErrorShown }: CurrentPasswordFieldProps): ReactElement {
  const { snapshot, messages } = useScreen();
  return (
    <PasswordField
      label={label}
      name="password"
      isNew={false}
      showLabel={messages.showPassword}
      hideLabel={messages.hidePassword}
      action={action}
      error={isErrorShown && snapshot.error === "invalid_credentials" ? messages.errors.invalid_credentials : undefined}
    />
  );
}
