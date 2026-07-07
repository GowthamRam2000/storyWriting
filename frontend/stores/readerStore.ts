"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

export type Theme = "parchment" | "white" | "dark" | "kids";
export type FontSize = "sm" | "md" | "lg";
export type LineHeight = "comfortable" | "normal" | "compact";

interface ReaderState {
  currentPage: number;
  fontSize: FontSize;
  lineHeight: LineHeight;
  theme: Theme;
  bookmarks: Record<string, number[]>;
  finishedStories: string[];
  setPage: (page: number) => void;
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
      setPage: (page) => set({ currentPage: page }),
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