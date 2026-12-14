import type { FieldProps } from "./FieldProps.js";

export interface PasswordFieldProps extends Omit<FieldProps, "type" | "button" | "autoComplete"> {
  /** Whether the password is being chosen, which lets password managers suggest one. */
  readonly isNew: boolean;
  readonly showLabel: string;
  readonly hideLabel: string;
}
