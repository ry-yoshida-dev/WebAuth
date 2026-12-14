import type { ReactNode } from "react";

import type { AuthSession } from "@web-auth/core";

import type { Language } from "@/domain/Language.js";
import type { MessageOverrides } from "@/domain/messagesOf.js";

export interface AuthScreenProps {
  /** From `useAuthSession`. */
  readonly session: AuthSession;
  /** Name, and logo if any, shown at the top. */
  readonly brand: ReactNode;
  /** Address of the terms of service, mentioned when signing up. */
  readonly termsUrl?: string | undefined;
  /** Address of the privacy policy, mentioned when signing up. */
  readonly privacyUrl?: string | undefined;
  /** Language decided by the application, which then shows its own switch unless `onLanguageChange` is given. */
  readonly language?: Language | undefined;
  /** Called when the user picks a language; needed only together with `language`. */
  readonly onLanguageChange?: ((language: Language) => void) | undefined;
  /** Texts replacing the standard ones. */
  readonly messages?: MessageOverrides | undefined;
  /** Icons by provider identifier, added to the standard ones. A service without one shows its first letter. */
  readonly providerIcons?: Readonly<Record<string, ReactNode>> | undefined;
}
