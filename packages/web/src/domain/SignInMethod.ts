import type { AuthConfig, Identity, SignedInStatus } from "@web-auth/core";

/** External service on the account screen. */
export interface SignInMethod {
  readonly providerId: string;
  readonly name: string;
  /** Account linked, or undefined when none is. */
  readonly label: string | undefined;
  readonly canUnlink: boolean;
}

/**
 * List the external services for the account screen: those offered, then those linked but no longer offered.
 *
 * @param status - The user signed in.
 * @param config - What the server is set up with.
 * @returns The services.
 */
export function signInMethodsOf(status: SignedInStatus, config: AuthConfig): readonly SignInMethod[] {
  const canUnlink: boolean = status.hasPassword || status.identities.length > 1;
  const labels = new Map<string, string>(status.identities.map((identity: Identity) => [identity.providerId, identity.label]));
  const offered: ReadonlySet<string> = new Set(config.providers.map((provider) => provider.id));
  const withdrawn = status.identities
    .filter((identity) => !offered.has(identity.providerId))
    .map((identity) => ({ id: identity.providerId, name: identity.providerId }));
  return [...config.providers, ...withdrawn].map((provider) => ({
    providerId: provider.id,
    name: provider.name,
    label: labels.get(provider.id),
    canUnlink,
  }));
}
