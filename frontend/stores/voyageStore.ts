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
  /** A flight down to a capital has been watched, so the next ones are shorter. */
  hasFlown: boolean;
  /** How far down /time the reader got, in pixels, so coming back from an empire lands there. */
  timeScroll: number;
  setTimeScroll: (y: number) => void;
  setYear: (year: number) => void;
  select: (id: string | null) => void;
  setOpened: () => void;
  setFlown: () => void;
}

/** The Pandyas and the Mahajanapadas open the timeline; from here on some empire always rules. */
export const FIRST_YEAR = -600;
export const LAST_YEAR = 1947;

/** A year's place along the timeline, 0 to 1. */
export function trackOf(year: number): number {
  return (year - FIRST_YEAR) / (LAST_YEAR - FIRST_YEAR);
}

/** The year at a place along the timeline. */
export function yearAt(track: number): number {
  return FIRST_YEAR + track * (LAST_YEAR - FIRST_YEAR);
}

/** Six empires share the land in 1300, spread from Assam to Madurai. */
export const START_YEAR = 1300;

export const useVoyageStore = create<VoyageState>((set) => ({
  year: START_YEAR,
  selectedId: null,
  opened: false,
  hasFlown: false,
  timeScroll: 0,
  setTimeScroll: (timeScroll) => set({ timeScroll }),
  setYear: (year) => set((s) => ({ year: realYear(year, s.year) })),
  select: (selectedId) => set({ selectedId }),
  setOpened: () => set({ opened: true }),
  setFlown: () => set({ hasFlown: true }),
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
