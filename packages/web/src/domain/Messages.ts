import type { AuthErrorCode } from "@web-auth/core";

/** Every text of the screens in one language. */
export interface Messages {
  readonly language: string;
  readonly loading: string;
  readonly working: string;
  readonly retry: string;
  readonly or: string;
  readonly email: string;
  readonly password: string;
  readonly newPassword: string;
  readonly currentPassword: string;
  readonly showPassword: string;
  readonly hidePassword: string;
  readonly passwordHint: (minLength: number) => string;
  readonly continueWith: (provider: string) => string;
  readonly backToSignIn: string;

  readonly signInTitle: string;
  readonly signInLead: string;
  readonly signIn: string;
  readonly forgotPassword: string;
  readonly noAccount: string;
  readonly createAccount: string;

  readonly signUpTitle: string;
  readonly signUpLead: string;
  readonly hasAccount: string;
  /** Sentence around the links to the terms and the privacy policy, whichever are given. */
  readonly agreement: { readonly before: string; readonly between: string; readonly after: string };
  readonly terms: string;
  readonly privacy: string;

  readonly verifyTitle: string;
  readonly verifyLead: (email: string) => string;
  readonly code: string;
  readonly codeHint: string;
  readonly verify: string;
  readonly codeMissing: string;
  readonly resendCode: string;
  readonly cancel: string;

  readonly completeEmailTitle: string;
  readonly completeEmailLead: (provider: string) => string;
  readonly confirmEmailLead: (provider: string) => string;
  readonly signingUpAs: (provider: string, label: string) => string;
  readonly sendCode: string;
  readonly sendCodeHint: string;

  readonly linkTitle: string;
  readonly linkLead: (provider: string) => string;
  readonly link: string;
  readonly useCode: string;
  readonly cancelLink: string;

  readonly resetRequestTitle: string;
  readonly resetRequestLead: string;
  readonly sendLink: string;
  readonly resetSentTitle: string;
  readonly resetSentLead: (email: string) => string;
  readonly resetSentHint: string;
  readonly resetTitle: string;
  readonly resetLead: string;
  readonly changePassword: string;
  readonly requestAnotherLink: string;

  readonly accountTitle: string;
  readonly passwordSet: string;
  readonly passwordNotSet: string;
  readonly change: string;
  readonly setPassword: string;
  readonly linkProvider: string;
  readonly unlinkProvider: string;
  readonly notLinked: string;
  readonly lastMethodHint: string;
  readonly signOut: string;
  readonly changePasswordTitle: string;
  readonly changePasswordLead: string;
  readonly backToAccount: string;

  readonly codeSentNotice: string;
  readonly passwordChangedNotice: string;
  readonly errors: Readonly<Record<AuthErrorCode, string>>;
}
