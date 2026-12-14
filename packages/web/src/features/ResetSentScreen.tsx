import type { ReactElement } from "react";

import { LinkButton } from "./LinkButton.js";
import type { ResetSentScreenProps } from "./ResetSentScreenProps.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";

/** Telling that a reset link is on its way, without telling whether the address is registered. */
export function ResetSentScreen({ email }: ResetSentScreenProps): ReactElement {
  const { session, snapshot, messages } = useScreen();
  const isSignedIn: boolean = snapshot.status.kind === "signed_in";
  return (
    <ScreenFrame title={messages.resetSentTitle} lead={messages.resetSentLead(email)}>
      <p className="web-auth-small">{messages.resetSentHint}</p>
      <p className="web-auth-foot">
        <LinkButton label={isSignedIn ? messages.accountTitle : messages.backToSignIn} onClick={() => session.show({ kind: "home" })} />
      </p>
    </ScreenFrame>
  );
}
