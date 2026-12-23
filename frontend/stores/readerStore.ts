"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

export type Theme = "palm" | "day" | "night" | "contrast";

export const THEMES: Theme[] = ["night", "palm", "day", "contrast"];

/**
 * Theme names before the palm-leaf redesign. They are still in some readers'
 * localStorage, so they map onto the nearest current theme.
 */
const LEGACY_THEMES: Record<string, Theme> = {
  parchment: "palm",
  kids: "palm",
  white: "day",
  dark: "night",
};

function toTheme(value: unknown): Theme {
  if (typeof value !== "string") return "night";
  if ((THEMES as string[]).includes(value)) return value as Theme;
  return LEGACY_THEMES[value] ?? "palm";
}
export const FONT_SIZES = ["sm", "md", "lg", "xl", "xxl"] as const;
export type FontSize = (typeof FONT_SIZES)[number];
export type LineHeight = "loose" | "comfortable" | "normal" | "compact";
/** Eczar, or one of two faces drawn to keep similar letters apart. */
export type Typeface = "book" | "clear" | "wide";
export type LetterSpacing = "normal" | "wide" | "wider";

/** Everything that decides how the words are set. */
export interface TextPrefs {
  fontSize: FontSize;
  lineHeight: LineHeight;
  typeface: Typeface;
  letterSpacing: LetterSpacing;
}

/** Help with reading, beyond the look of the text. */
export interface ReadingAids {
  /** Dims all but the lines being read. */
  guide: boolean;
  /** No turning leaves or drifting light, whatever the device setting says. */
  still: boolean;
  /** The rustle of a page pulled by hand. */
  pageSound: boolean;
  /** Speed of the read-aloud voice. */
  voiceRate: number;
}

/** Furthest page reached in a story, so the library can show real progress. */
export interface StoryProgress {
  page: number;
  total: number;
}

/** The story open most recently, with enough to link back without a fetch. */
export interface LastRead {
  storyId: string;
  empireId: string;
  title: string;
}

/** On wide screens: two facing pages that turn, or one page that scrolls. */
export type Layout = "book" | "scroll";

interface ReaderState extends TextPrefs, ReadingAids {
  setPrefs: (prefs: Partial<TextPrefs & ReadingAids>) => void;
  lastRead: LastRead | null;
  /** Empire of every story opened. Story ids do not always carry it. */
  storyEmpires: Record<string, string>;
  layout: Layout;
  setLastRead: (lastRead: LastRead) => void;
  setLayout: (layout: Layout) => void;
  currentPage: number;
  /** Null until chosen: the page then follows the app, night or palm leaf. */
  theme: Theme | null;
  bookmarks: Record<string, number[]>;
  finishedStories: string[];
  /** Keyed by story id. `currentPage` above is global and cannot serve this. */
  progress: Record<string, StoryProgress>;
  setPage: (page: number) => void;
  setProgress: (storyId: string, page: number, total: number) => void;
  setTheme: (theme: Theme | null) => void;
  toggleBookmark: (storyId: string, page: number) => void;
  markFinished: (storyId: string) => void;
}

export const useReaderStore = create<ReaderState>()(
  persist(
    (set, get) => ({
      lastRead: null,
      storyEmpires: {},
      layout: "book",
      setLastRead: (lastRead) =>
        set({ lastRead, storyEmpires: { ...get().storyEmpires, [lastRead.storyId]: lastRead.empireId } }),
      setLayout: (layout) => set({ layout }),
      currentPage: 1,
      fontSize: "md",
      lineHeight: "comfortable",
      typeface: "book",
      letterSpacing: "normal",
      guide: false,
      still: false,
      pageSound: true,
      voiceRate: 1,
      setPrefs: (prefs) => set(prefs),
      // Night suits the dark title-screen frame; Palm and Day stay one tap away.
      theme: null,
      bookmarks: {},
      finishedStories: [],
      progress: {},
      setPage: (page) => set({ currentPage: page }),
      setProgress: (storyId, page, total) => {
        const existing = get().progress[storyId];
        // Only ever advance: flipping back to re-read a page is not a regression.
        if (existing && existing.page >= page && existing.total === total) return;
        set({
          progress: {
            ...get().progress,
            [storyId]: { page: Math.max(page, existing?.page ?? 0), total },
          },
        });
      },
      setTheme: (theme) => set({ theme }),
      toggleBookmark: (storyId, page) => {
        const b = { ...get().bookmarks };
        const pages = new Set(b[storyId] || []);
        if (pages.has(page)) pages.delete(page);
        else pages.add(page);
        b[storyId] = Array.from(pages).sort((a, b) => a - b);
        set({ bookmarks: b });
      },
      markFinished: (storyId) => {
        const finished = get().finishedStories;
        if (finished.includes(storyId)) return;
        set({ finishedStories: [...finished, storyId] });
      },
    }),
    {
      name: "indian-empires-reader",
      version: 2,
      migrate: (persisted) => {
        const state = (persisted ?? {}) as Partial<ReaderState>;
        const theme = state.theme == null ? null : toTheme(state.theme);
        // Version 1 stored "night" for everyone who never chose; let those pages follow the app.
        return { ...state, theme: theme === "night" ? null : theme } as ReaderState;
      },
      // Guards against a value written by an older tab after migration ran.
      merge: (persisted, current) => {
        const state = (persisted ?? {}) as Partial<ReaderState>;
        return { ...current, ...state, theme: state.theme == null ? current.theme : toTheme(state.theme) };
      },
    },
  ),
);