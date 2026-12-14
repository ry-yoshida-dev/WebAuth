import type { ReactElement } from "react";

import type { AuthView } from "@web-auth/core";

import { AccountScreen } from "./AccountScreen.js";
import { ChangePasswordScreen } from "./ChangePasswordScreen.js";
import { CompleteEmailScreen } from "./CompleteEmailScreen.js";
import { ConfirmLinkScreen } from "./ConfirmLinkScreen.js";
import { ForgotPasswordScreen } from "./ForgotPasswordScreen.js";
import { ResetPasswordScreen } from "./ResetPasswordScreen.js";
import { ResetSentScreen } from "./ResetSentScreen.js";
import { useScreen } from "./ScreenContext.js";
import { SignInScreen } from "./SignInScreen.js";
import { SignUpScreen } from "./SignUpScreen.js";
import { VerifyCodeScreen } from "./VerifyCodeScreen.js";

/** The screen for the view the user chose, or else for the status. */
export function CurrentScreen(): ReactElement {
  const { status, view } = useScreen().snapshot;
  switch (view.kind) {
    case "home":
      break;
    case "sign_up":
      return <SignUpScreen />;
    case "forgot_password":
      return <ForgotPasswordScreen />;
    case "reset_sent":
      return <ResetSentScreen email={view.email} />;
    case "reset_password":
      return <ResetPasswordScreen token={view.token} />;
    case "change_password":
      return <ChangePasswordScreen />;
    default:
      return unreachable(view);
  }
  switch (status.kind) {
    case "signed_out":
      return <SignInScreen />;
    case "complete_email":
      return <CompleteEmailScreen identity={status.identity} email={status.email} />;
    case "confirm_link":
      return <ConfirmLinkScreen identity={status.identity} email={status.email} />;
    case "verify_code":
      return <VerifyCodeScreen email={status.email} />;
    case "signed_in":
      return <AccountScreen status={status} />;
    default:
      return unreachable(status);
  }
}

function unreachable(value: never): never {
  throw new TypeError(`Unknown screen: ${JSON.stringify(value satisfies AuthView)}`);
}
