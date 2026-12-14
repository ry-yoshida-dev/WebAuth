import type { ReactElement } from "react";

import type { GlyphProps } from "./GlyphProps.js";

const paths = {
  mail: "M3 5h18v14H3zM3 7l9 6 9-6",
  enter: "M4 12h15M13 6l6 6-6 6",
  user: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c0-4 3.5-6 8-6s8 2 8 6",
  check: "m5 12 5 5 9-10",
  eye: "M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z",
  eyeOff: "M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12zM4 4l16 16",
  link: "M10 14a4 4 0 0 0 6 0l4-4a4 4 0 0 0-6-6l-1 1M14 10a4 4 0 0 0-6 0l-4 4a4 4 0 0 0 6 6l1-1",
  unlink: "M6 6l12 12M18 6 6 18",
  warning: "M12 7v6M12 17v.01M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20z",
  key: "M8 19a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM11 12l9-9M16 7l3 3",
  signOut: "M14 4H5v16h9M10 12h11M17 8l4 4-4 4",
  retry: "M20 12a8 8 0 1 1-2.5-5.8M20 3v5h-5",
} as const;

/** Name of a drawing. */
export type GlyphName = keyof typeof paths;

/** Line drawing beside a text, or inside a button that has a label of its own. */
export function Glyph({ name }: GlyphProps): ReactElement {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={paths[name]} />
    </svg>
  );
}
