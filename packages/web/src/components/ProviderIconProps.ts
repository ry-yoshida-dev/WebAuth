import type { ReactNode } from "react";

export interface ProviderIconProps {
  /** Icon of the service, or undefined to show the first letter of its name. */
  readonly icon: ReactNode;
  readonly name: string;
}
