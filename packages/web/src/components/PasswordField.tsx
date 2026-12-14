import { useState, type ReactElement } from "react";

import { Field } from "./Field.js";
import { Glyph } from "./Glyph.js";
import type { PasswordFieldProps } from "./PasswordFieldProps.js";

/** Field for a password, which can be made readable. */
export function PasswordField({ isNew, showLabel, hideLabel, ...field }: PasswordFieldProps): ReactElement {
  const [isShown, setIsShown] = useState(false);
  const buttonLabel: string = isShown ? hideLabel : showLabel;
  return (
    <Field
      {...field}
      type={isShown ? "text" : "password"}
      autoComplete={isNew ? "new-password" : "current-password"}
      autoCapitalize="none"
      spellCheck={false}
      className="web-auth-password"
      button={
        <button type="button" className="web-auth-reveal" onClick={() => setIsShown(!isShown)} aria-label={buttonLabel} title={buttonLabel}>
          <Glyph name={isShown ? "eyeOff" : "eye"} />
        </button>
      }
    />
  );
}
