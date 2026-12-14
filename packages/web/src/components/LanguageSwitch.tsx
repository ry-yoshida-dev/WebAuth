import type { ReactElement } from "react";

import { languageNames, languages } from "@/domain/Language.js";

import type { LanguageSwitchProps } from "./LanguageSwitchProps.js";

/** Switch between the languages, each named in itself. */
export function LanguageSwitch({ label, language, onChange }: LanguageSwitchProps): ReactElement {
  return (
    <div className="web-auth-languages" role="group" aria-label={label}>
      {languages.map((option) => (
        <button key={option} type="button" lang={option} aria-pressed={option === language} onClick={() => onChange(option)}>
          {languageNames[option]}
        </button>
      ))}
    </div>
  );
}
