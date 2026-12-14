import type { ComponentProps, ReactNode } from "react";

export interface FieldProps extends Readonly<Omit<ComponentProps<"input">, "id">> {
  readonly label: string;
  readonly hint?: string | undefined;
  /** Replaces the hint. */
  readonly error?: string | undefined;
  /** Link shown opposite the label. */
  readonly action?: ReactNode;
  /** Button shown inside the field. */
  readonly button?: ReactNode;
}
