"use client";

import { create } from "zustand";

/** There is no year 0: 1 BCE is followed by 1 CE. */
function realYear(next: number, from: number): number {
  const year = Math.round(Math.min(LAST_YEAR, Math.max(FIRST_YEAR, next)));
  return year === 0 ? (from < 0 ? 1 : -1) : year;
}

interface VoyageState {
  /** Signed year on the home map; kept while browsing so returning lands where you left. */
  year: number;
  selectedId: string | null;
  /** The opening sweep through time plays once per visit. */
  opened: boolean;
  setYear: (year: number) => void;
  select: (id: string | null) => void;
  setOpened: () => void;
}

export const FIRST_YEAR = -600;
export const LAST_YEAR = 1947;
/** Six empires share the land in 1300, spread from Assam to Madurai. */
export const START_YEAR = 1300;

export const useVoyageStore = create<VoyageState>((set) => ({
  year: START_YEAR,
  selectedId: null,
  opened: false,
  setYear: (year) => set((s) => ({ year: realYear(year, s.year) })),
  select: (selectedId) => set({ selectedId }),
  setOpened: () => set({ opened: true }),
}));
