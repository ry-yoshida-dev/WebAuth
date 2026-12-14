import { useEffect, useRef, type ReactElement } from "react";

import type { AuthNotice } from "@web-auth/core";

import { Banner } from "@/components/Banner.js";
import type { Messages } from "@/domain/Messages.js";

import { useScreen } from "./ScreenContext.js";
import type { ScreenFrameProps } from "./ScreenFrameProps.js";

/** Title of a screen, and the messages about the whole of it. */
export function ScreenFrame({ title, lead, fieldErrors = [], children }: ScreenFrameProps): ReactElement {
  const { snapshot, messages } = useScreen();
  const heading = useRef<HTMLHeadingElement>(null);

  // Keyboard and screen reader users would otherwise stay where the button of the previous screen was.
  useEffect(() => {
    if (document.activeElement === document.body) {
      heading.current?.focus({ preventScroll: true });
    }
  }, []);

  return (
    <>
      <h1 ref={heading} tabIndex={-1}>
        {title}
      </h1>
      <p className="web-auth-lead">{lead}</p>
      {snapshot.error !== undefined && !fieldErrors.includes(snapshot.error) && (
        <Banner kind="error">{messages.errors[snapshot.error]}</Banner>
      )}
      {snapshot.notice !== undefined && <Banner kind="success">{noticeText(snapshot.notice, messages)}</Banner>}
      {children}
    </>
  );
}

function noticeText(notice: AuthNotice, messages: Messages): string {
  switch (notice) {
    case "code_sent":
      return messages.codeSentNotice;
    case "password_changed":
      return messages.passwordChangedNotice;
  }
}
