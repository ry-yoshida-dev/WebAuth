import type { ReactElement } from "react";

import { ProviderIcon } from "@/components/ProviderIcon.js";
import { providerNameOf } from "@/domain/providerNameOf.js";

import { AuthForm } from "./AuthForm.js";
import { EmailField } from "./EmailField.js";
import { LinkButton } from "./LinkButton.js";
import type { PendingIdentityProps } from "./PendingIdentityProps.js";
import { useScreen } from "./ScreenContext.js";
import { ScreenFrame } from "./ScreenFrame.js";

/** Giving, or confirming, the address an external service did not vouch for. */
export function CompleteEmailScreen({ identity, email }: PendingIdentityProps): ReactElement {
  const { session, snapshot, messages, icons } = useScreen();
  const provider: string = providerNameOf(identity, snapshot.config);
  const lead: string = email === "" ? messages.completeEmailLead(provider) : messages.confirmEmailLead(provider);
  return (
    <ScreenFrame title={messages.completeEmailTitle} lead={lead} fieldErrors={["invalid_email"]}>
      <div className="web-auth-info">
        <ProviderIcon icon={icons[identity.providerId]} name={provider} />
        <p>{messages.signingUpAs(provider, identity.label)}</p>
      </div>
      <AuthForm submitLabel={messages.sendCode} glyph="mail" onSubmit={(fields) => session.completeEmail(fields.get("email") ?? "")}>
        <EmailField defaultValue={email} hint={messages.sendCodeHint} />
      </AuthForm>
      <p className="web-auth-foot">
        <LinkButton label={messages.cancel} onClick={() => void session.cancelPending()} />
      </p>
    </ScreenFrame>
  );
}
