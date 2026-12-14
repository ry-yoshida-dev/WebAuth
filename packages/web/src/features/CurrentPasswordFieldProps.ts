import type { ReactNode } from "react";

export interface CurrentPasswordFieldProps {
  readonly label: string;
  readonly action?: ReactNode;
  /** Whether a wrong password is shown at the field. When signing in it is not, as the address may be wrong as well. */
  readonly isErrorShown: boolean;
}
