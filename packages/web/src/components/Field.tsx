import { useId, type ReactElement } from "react";

import type { FieldProps } from "./FieldProps.js";

/** Text field with its label, and room kept for a message so that nothing moves when one appears. */
export function Field({ label, hint, error, action, button, className = "", ...input }: FieldProps): ReactElement {
  const id: string = useId();
  return (
    <div className="web-auth-field">
      <div className="web-auth-label">
        <label htmlFor={id}>{label}</label>
        {action}
      </div>
      <div className="web-auth-input">
        <input {...input} id={id} className={className} required aria-invalid={error !== undefined} aria-describedby={`${id}-message`} />
        {button}
      </div>
      <p id={`${id}-message`} className={error === undefined ? "web-auth-hint" : "web-auth-hint web-auth-error-text"} aria-live="polite">
        {error ?? hint}
      </p>
    </div>
  );
}
