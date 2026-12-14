import { languages, type Language } from "./Language.js";

/**
 * Choose the first language the screens are written in.
 *
 * @param preferred - Language tags such as `ja-JP`, the most preferred first.
 * @returns The language, English when none matches.
 */
export function chooseLanguage(preferred: readonly string[]): Language {
  for (const tag of preferred) {
    const match: Language | undefined = languages.find((language) => language === tag.toLowerCase().split("-")[0]);
    if (match !== undefined) {
      return match;
    }
  }
  return "en";
}
