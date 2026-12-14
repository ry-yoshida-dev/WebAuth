import type { AuthConfig, Identity } from "@web-auth/core";

/**
 * Name of the service an external account belongs to.
 *
 * @param identity - The external account.
 * @param config - What the server is set up with.
 * @returns The name.
 */
export function providerNameOf(identity: Identity, config: AuthConfig): string {
  return config.providers.find((provider) => provider.id === identity.providerId)?.name ?? identity.providerId;
}
