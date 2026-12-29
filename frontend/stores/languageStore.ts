"use client";

import { useCallback } from "react";
import toast from "react-hot-toast";
import { create } from "zustand";
import { api } from "@/lib/api";

export type Language = "en" | "ta";
type Value = string | number | false | null | undefined;
/** Words written in English in the code, given back in the reader's language, with {0}, {1}… filled in. */
export type Say = (text: string | undefined, ...values: Value[]) => string;
type Titles = Record<string, { title: string; subtitle?: string }>;

/** Also read by the inline script in app/layout.tsx, before this bundle loads. */
const KEY = "indian-empires-language";

const fill = (text: string, values: string[]) => text.replace(/\{(\d)\}/g, (_, i) => values[Number(i)] ?? "");
const plain = (value: Value) => (value || value === 0 ? String(value) : "");
const inEnglish: Say = (text = "", ...values) => fill(text, values.map(plain));

/** "c. 300 BCE – 1279 CE" with the age before the number, where Tamil puts it. */
function tamilYears(text: string): string | null {
  const found = /^(c\. )?(\d+)(?: (BCE|CE))?(?: – (\d+))? ?(BCE|CE)?$/.exec(text);
  if (!found || !(found[3] || found[5])) return null;
  const [, about, from, fromAge, to, age] = found;
  const said = (a?: string) => (a === "BCE" ? "கி.மு. " : a === "CE" ? "கி.பி. " : "");
  const first = `${about ? "சுமார் " : ""}${said(fromAge ?? age)}${from}`;
  return to ? `${first} – ${fromAge && fromAge !== age ? said(age) : ""}${to}` : first;
}

function sayWith(words: Record<string, string>): Say {
  // A name or a year that fills a gap is said in Tamil too.
  const one = (text: string) => words[text] ?? tamilYears(text) ?? text;
  return (text = "", ...values) => fill(one(text), values.map((v) => one(plain(v))));
}

interface LanguageState {
  /** The server renders English; the reader's own choice arrives in followLanguage. */
  language: Language;
  /** False until we know which language this reader wants. */
  known: boolean;
  say: Say;
  titles: Titles;
  choose: (language: Language) => Promise<void>;
}

export const useLanguageStore = create<LanguageState>()((set, get) => ({
  language: "en",
  known: false,
  say: inEnglish,
  titles: {},
  choose: async (language) => {
    if (language === "ta") {
      let words: Record<string, string>;
      try {
        words = (await import("@/lib/tamil")).TAMIL;
      } catch {
        set({ known: true });
        toast.error("Tamil did not load. Check your connection and try again.");
        return;
      }
      set({ language, known: true, say: sayWith(words) });
      if (!Object.keys(get().titles).length) {
        api
          .getStoryTitles("ta")
          .then((titles) => set({ titles }))
          .catch((error) => console.error("Tamil story titles did not load", error));
      }
    } else {
      set({ language, known: true, say: inEnglish });
    }
    document.documentElement.lang = language === "ta" ? "ta" : "en-IN";
    try {
      localStorage.setItem(KEY, language);
    } catch {
      // Private browsing: the choice lasts for this visit.
    }
  },
}));

/** Takes over from the inline script. */
export function followLanguage() {
  void useLanguageStore.getState().choose(document.documentElement.lang === "ta" ? "ta" : "en");
}

export const useSay = () => useLanguageStore((s) => s.say);

/** A story under its title in the reader's language; as it is when there is none. */
export function useTitled(): <T extends { id: string }>(story: T) => T {
  const titles = useLanguageStore((s) => (s.language === "ta" ? s.titles : null));
  return useCallback((story) => (titles?.[story.id] ? { ...story, ...titles[story.id] } : story), [titles]);
}
