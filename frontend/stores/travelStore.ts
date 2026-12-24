"use client";

import { create } from "zustand";

/** Where the opening starts: a point on the map, the box of the picture that was chosen, or a picture that fills the window already. */
export type TravelOrigin = { kind: "window" } | { kind: "point"; x: number; y: number } | { kind: "rect"; rect: DOMRect };

export interface Trip {
  href: string;
  image: string;
  origin: TravelOrigin;
}

interface TravelState {
  trip: Trip | null;
  /** Set by the destination once it can be seen; the veil then lifts. */
  arrived: boolean;
  depart: (trip: Trip) => void;
  arrive: () => void;
  clear: () => void;
}

/**
 * One picture carries the reader between screens. The screen being left calls
 * `depart` with the picture that was chosen; TravelVeil grows it to fill the
 * window and changes the route underneath; the next screen, which opens on
 * that same picture, calls `arrive`.
 */
export const useTravelStore = create<TravelState>((set) => ({
  trip: null,
  arrived: false,
  depart: (trip) => set({ trip, arrived: false }),
  arrive: () => set({ arrived: true }),
  clear: () => set({ trip: null, arrived: false }),
}));

/** Plain left click only: new-tab and modified clicks must keep working. */
export function shouldTravel(event: { metaKey: boolean; ctrlKey: boolean; shiftKey: boolean; altKey: boolean; button: number }) {
  return (
    !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey && event.button === 0 &&
    !window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}
