import type { ReactElement, SubmitEvent } from "react";

import { Glyph } from "@/components/Glyph.js";

import type { AuthFormProps } from "./AuthFormProps.js";
import { useScreen } from "./ScreenContext.js";

/** Fields and the button sending them. The server checks them, so that the messages follow the chosen language. */
export function AuthForm({ submitLabel, glyph, onSubmit, children }: AuthFormProps): ReactElement {
  const { snapshot, messages } = useScreen();
  const submit = (event: SubmitEvent<HTMLFormElement>): void => {
    event.preventDefault();
    const fields = new Map<string, string>();
    for (const [name, value] of new FormData(event.currentTarget)) {
      if (typeof value === "string") {
        fields.set(name, value);
      }
    }
    void onSubmit(fields);
  };
  return (
    <form onSubmit={submit} noValidate>
      {children}
      <button type="submit" className="web-auth-button web-auth-main" disabled={snapshot.isBusy}>
        {snapshot.isBusy ? <span className="web-auth-spinner" /> : <Glyph name={glyph} />}
        {snapshot.isBusy ? messages.working : submitLabel}
      </button>
    </form>
  );
}
