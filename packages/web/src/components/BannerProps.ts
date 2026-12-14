import type { ReactNode } from "react";

export interface BannerProps {
  readonly kind: "error" | "success";
  readonly children: ReactNode;
}
