import { useState } from "react";

import { chooseLanguage } from "@/domain/chooseLanguage.js";
import type { Language } from "@/domain/Language.js";

const STORAGE_KEY = "web-auth-language";

/**
 * Keep the language of the screens: the one last chosen in this browser, or else the browser's own.
 *
 * @returns The language, and the function changing it.
 */
export function useLanguage(): readonly [Language, (language: Language) => void] {
  const [language, setLanguage] = useState<Language>(() => chooseLanguage([...readStored(), ...navigator.languages]));
  const change = (chosen: Language): void => {
    setLanguage(chosen);
    store(chosen);
  };
  return [language, change];
}

// Browsers set to block site data throw on any use of the storage; the choice then lasts until the page is closed.
function readStored(): readonly string[] {
  try {
    const stored: string | null = window.localStorage.getItem(STORAGE_KEY);
    return stored === null ? [] : [stored];
  } catch {
    return [];
  }
}

function store(language: Language): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, language);
  } catch {
    // Nothing to do: the choice still holds for this page.
  }
}
