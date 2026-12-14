import { englishMessages } from "./englishMessages.js";
import { japaneseMessages } from "./japaneseMessages.js";
import type { Language } from "./Language.js";
import type { Messages } from "./Messages.js";

/** Texts replacing the standard ones, in each language. */
export type MessageOverrides = Readonly<Partial<Record<Language, Partial<Messages>>>>;

const standardMessages: Readonly<Record<Language, Messages>> = { ja: japaneseMessages, en: englishMessages };

/**
 * Put together the texts of a language.
 *
 * @param language - The language.
 * @param overrides - Texts replacing the standard ones.
 * @returns The texts.
 */
export function messagesOf(language: Language, overrides?: MessageOverrides): Messages {
  return { ...standardMessages[language], ...overrides?.[language] };
}
