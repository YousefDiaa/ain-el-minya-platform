"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { ar } from "@/lib/i18n/ar";
import { en } from "@/lib/i18n/en";

export type Locale = "ar" | "en";
export type TranslationKey = keyof typeof ar;

interface LanguageContextType {
  locale: Locale;
  dir: "rtl" | "ltr";
  isArabic: boolean;
  t: (key: TranslationKey) => string;
  setLocale: (locale: Locale) => void;
  toggleLocale: () => void;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

const dictionaries = {
  ar,
  en,
};

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [locale, setLocaleState] = useState<Locale>("ar");
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem("ain_minya_locale") as Locale | null;
    if (saved && (saved === "ar" || saved === "en")) {
      setLocaleState(saved);
    }
    setMounted(true);
  }, []);

  const dir: "rtl" | "ltr" = locale === "ar" ? "rtl" : "ltr";
  const isArabic = locale === "ar";

  useEffect(() => {
    if (typeof document !== "undefined") {
      document.documentElement.lang = locale;
      document.documentElement.dir = dir;
      document.documentElement.classList.remove("rtl", "ltr");
      document.documentElement.classList.add(dir);
    }
  }, [locale, dir]);

  const setLocale = (newLocale: Locale) => {
    setLocaleState(newLocale);
    localStorage.setItem("ain_minya_locale", newLocale);
  };

  const toggleLocale = () => {
    const next: Locale = locale === "ar" ? "en" : "ar";
    setLocale(next);
  };

  const t = (key: TranslationKey): string => {
    return dictionaries[locale][key] || dictionaries["ar"][key] || (key as string);
  };

  return (
    <LanguageContext.Provider value={{ locale, dir, isArabic, t, setLocale, toggleLocale }}>
      <div dir={dir} className={locale === "ar" ? "font-arabic" : "font-english"}>
        {children}
      </div>
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  if (!ctx) {
    throw new Error("useLanguage must be used within a LanguageProvider");
  }
  return ctx;
}
