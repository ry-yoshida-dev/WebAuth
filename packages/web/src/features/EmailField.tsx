import type { ReactElement } from "react";

import { Field } from "@/components/Field.js";

import type { EmailFieldProps } from "./EmailFieldProps.js";
import { useScreen } from "./ScreenContext.js";

/** Field named `email`. */
export function EmailField({ defaultValue, hint }: EmailFieldProps): ReactElement {
  const { snapshot, messages } = useScreen();
  return (
    <Field
      label={messages.email}
      name="email"
      type="email"
      autoComplete="username"
      defaultValue={defaultValue}
      hint={hint}
      error={snapshot.error === "invalid_email" ? messages.errors.invalid_email : undefined}
    />
  );
}
