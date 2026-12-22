"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";
import { startDrone, stopDrone } from "@/lib/sound";

interface SoundState {
  on: boolean;
  toggle: () => void;
}

/** Sound is off until the reader asks for it, then remembered on this device. */
export const useSoundStore = create<SoundState>()(
  persist(
    (set, get) => ({
      on: false,
      toggle: () => {
        const on = !get().on;
        set({ on });
        if (on) startDrone();
        else stopDrone();
      },
    }),
    { name: "indian-empires-sound" },
  ),
);
