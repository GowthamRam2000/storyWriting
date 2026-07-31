"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

export type Theme = "parchment" | "white" | "dark" | "kids";
export type FontSize = "sm" | "md" | "lg";
export type LineHeight = "comfortable" | "normal" | "compact";

/** Furthest page reached in a story, so the library can show real progress. */
export interface StoryProgress {
  page: number;
  total: number;
}

interface ReaderState {
  currentPage: number;
  fontSize: FontSize;
  lineHeight: LineHeight;
  theme: Theme;
  bookmarks: Record<string, number[]>;
  finishedStories: string[];
  /** Keyed by story id. `currentPage` above is global and cannot serve this. */
  progress: Record<string, StoryProgress>;
  setPage: (page: number) => void;
  setProgress: (storyId: string, page: number, total: number) => void;
  setFontSize: (size: FontSize) => void;
  setLineHeight: (lh: LineHeight) => void;
  setTheme: (theme: Theme) => void;
  toggleBookmark: (storyId: string, page: number) => void;
  markFinished: (storyId: string) => void;
}

export const useReaderStore = create<ReaderState>()(
  persist(
    (set, get) => ({
      currentPage: 1,
      fontSize: "md",
      lineHeight: "comfortable",
      theme: "parchment",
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
      setFontSize: (fontSize) => set({ fontSize }),
      setLineHeight: (lineHeight) => set({ lineHeight }),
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
    { name: "indian-empires-reader" },
  ),
);