import type { Language } from "@/domain/Language.js";

export interface LanguageSwitchProps {
  readonly label: string;
  readonly language: Language;
  readonly onChange: (language: Language) => void;
}
