import type { ReactElement } from "react";

import { ProviderIcon } from "@/components/ProviderIcon.js";
import { providerNameOf } from "@/domain/providerNameOf.js";

import { AuthForm } from "./AuthForm.js";
import { CurrentPasswordField } from "./CurrentPasswordField.js";
import { LinkButton } from "./LinkButton.js";
import type { PendingIdentityProps } from "./PendingIdentityProps.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";

/** Linking an external account to the registered user with the same address, once proven to be the same person. */
export function ConfirmLinkScreen({ identity, email }: PendingIdentityProps): ReactElement {
  const { session, snapshot, messages, icons } = useScreen();
  const provider: string = providerNameOf(identity, snapshot.config);
  return (
    <ScreenFrame title={messages.linkTitle} lead={messages.linkLead(provider)} fieldErrors={["invalid_credentials"]}>
      <div className="web-auth-info">
        <ProviderIcon icon={icons[identity.providerId]} name={provider} />
        <p>{email}</p>
      </div>
      <AuthForm submitLabel={messages.link} glyph="link" onSubmit={(fields) => session.confirmLink(fields.get("password") ?? "")}>
        <CurrentPasswordField
          label={messages.currentPassword}
          isErrorShown
          action={<LinkButton label={messages.useCode} onClick={() => void session.sendCode()} />}
        />
      </AuthForm>
      <p className="web-auth-foot">
        <LinkButton label={messages.cancelLink} onClick={() => void session.cancelPending()} />
      </p>
    </ScreenFrame>
  );
}
