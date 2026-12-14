import type { ReactElement } from "react";

import type { ProviderIconProps } from "./ProviderIconProps.js";

/** Icon of an external service. */
export function ProviderIcon({ icon, name }: ProviderIconProps): ReactElement {
  return (
    <span className="web-auth-provider-icon" aria-hidden="true">
      {icon ?? <span className="web-auth-initial">{Array.from(name)[0]?.toUpperCase()}</span>}
    </span>
  );
}
