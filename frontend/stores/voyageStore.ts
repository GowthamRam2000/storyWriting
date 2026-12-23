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
  /** The opening sweep through time plays on a reader's first visit. */
  opened: boolean;
  setYear: (year: number) => void;
  select: (id: string | null) => void;
  setOpened: () => void;
}

export const FIRST_YEAR = -2600;
export const LAST_YEAR = 1947;

/**
 * The timeline is folded before 600 BCE: only the Indus cities stand there, and
 * at one scale they would squeeze every later reign into half the strip.
 */
export const FOLD_YEAR = -600;
const FOLD_AT = 0.18;

/** A year's place along the timeline, 0 to 1. */
export function trackOf(year: number): number {
  return year < FOLD_YEAR
    ? (FOLD_AT * (year - FIRST_YEAR)) / (FOLD_YEAR - FIRST_YEAR)
    : FOLD_AT + ((1 - FOLD_AT) * (year - FOLD_YEAR)) / (LAST_YEAR - FOLD_YEAR);
}

/** The year at a place along the timeline. */
export function yearAt(track: number): number {
  return track < FOLD_AT
    ? FIRST_YEAR + (track / FOLD_AT) * (FOLD_YEAR - FIRST_YEAR)
    : FOLD_YEAR + ((track - FOLD_AT) / (1 - FOLD_AT)) * (LAST_YEAR - FOLD_YEAR);
}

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

const OPENING_KEY = "indian-empires-opening";

export function hasSeenOpening(): boolean {
  try {
    return localStorage.getItem(OPENING_KEY) === "seen";
  } catch {
    return false;
  }
}

export function rememberOpening() {
  try {
    localStorage.setItem(OPENING_KEY, "seen");
  } catch {
    // Private browsing: it plays again next time.
  }
}
