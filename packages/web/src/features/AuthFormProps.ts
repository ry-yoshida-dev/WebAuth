import type { ReactNode } from "react";

import type { GlyphName } from "@/components/Glyph.js";

export interface AuthFormProps {
  readonly submitLabel: string;
  readonly glyph: GlyphName;
  /** Called with the fields by name. */
  readonly onSubmit: (fields: ReadonlyMap<string, string>) => Promise<void>;
  readonly children: ReactNode;
}
