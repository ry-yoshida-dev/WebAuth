/** Language of the screens. */
export type Language = "ja" | "en";

/** The languages, each with its own name for the switch. */
export const languageNames: Readonly<Record<Language, string>> = { ja: "日本語", en: "English" };

/** The languages, in the order shown. */
export const languages: readonly Language[] = ["ja", "en"];
