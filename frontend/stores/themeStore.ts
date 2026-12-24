"use client";

import { flushSync } from "react-dom";
import { create } from "zustand";
import { useReaderStore } from "@/stores/readerStore";

export type AppTheme = "dark" | "light";

/** Also read by the inline script in app/layout.tsx, before this bundle loads. */
const KEY = "indian-empires-theme";
const LIGHT = "(prefers-color-scheme: light)";

interface ThemeState {
  /** The server renders dark; the real value arrives in followDevice. */
  theme: AppTheme;
  /** Switches, spreading the new light out from a point on screen. */
  toggle: (from: { x: number; y: number }) => void;
}

function apply(theme: AppTheme) {
  document.documentElement.dataset.theme = theme;
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", theme === "light" ? "#F7F9FD" : "#0B0F2B");
  useThemeStore.setState({ theme });
}

export const useThemeStore = create<ThemeState>()((_, get) => ({
  theme: "dark",
  toggle: ({ x, y }) => {
    const next: AppTheme = get().theme === "light" ? "dark" : "light";
    try {
      localStorage.setItem(KEY, next);
    } catch {
      // Private browsing: the choice lasts for this visit.
    }
    const change = () => {
      apply(next);
      // The page being read goes along, unless its reader needs high contrast.
      const reader = useReaderStore.getState();
      if (reader.theme !== "contrast") reader.setTheme(null);
    };
    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches || useReaderStore.getState().still;
    if (still || !document.startViewTransition) return change();
    const reach = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    document
      .startViewTransition(() => flushSync(change))
      .ready.then(() =>
        document.documentElement.animate(
          { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${reach}px at ${x}px ${y}px)`] },
          { duration: 700, easing: "cubic-bezier(0.22, 1, 0.36, 1)", pseudoElement: "::view-transition-new(root)" },
        ),
      )
      .catch(() => {
        // The browser skipped the effect; the theme itself has changed.
      });
  },
}));

/** Takes over from the inline script, and tracks the device until a choice is made. */
export function followDevice() {
  apply(document.documentElement.dataset.theme === "light" ? "light" : "dark");
  const media = window.matchMedia(LIGHT);
  const onChange = () => {
    let chosen: string | null = null;
    try {
      chosen = localStorage.getItem(KEY);
    } catch {
      // Unreadable storage counts as no choice.
    }
    if (!chosen) apply(media.matches ? "light" : "dark");
  };
  media.addEventListener("change", onChange);
  return () => media.removeEventListener("change", onChange);
}
