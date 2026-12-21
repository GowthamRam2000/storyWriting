"use client";

import { create } from "zustand";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { useEffect } from "react";

interface ProgressState {
  active: number;
  start: (key: string) => void;
  done: (key: string) => void;
}

const tracked = new Set<string>();

export const useNavigationProgress = create<ProgressState>((set, get) => ({
  active: 0,
  start: (key: string) => {
    if (tracked.has(key)) return;
    tracked.add(key);
    set({ active: get().active + 1 });
  },
  done: (key: string) => {
    if (!tracked.has(key)) return;
    tracked.delete(key);
    set({ active: Math.max(0, get().active - 1) });
  },
}));

export function useTrackQuery(key: string, loading: boolean) {
  const start = useNavigationProgress((s) => s.start);
  const done = useNavigationProgress((s) => s.done);
  useEffect(() => {
    if (loading) start(key);
    else done(key);
    return () => done(key);
  }, [key, loading, start, done]);
}

/**
 * A 3px turmeric bar along the top of the viewport while anything tracked is
 * loading. It creeps towards 90% (slowing as it goes, since the real duration
 * is unknown), then fills and fades when the work finishes. With reduced
 * motion it simply appears and disappears.
 */
export default function NavigationProgress() {
  const active = useNavigationProgress((s) => s.active);
  const reduce = useReducedMotion();
  const visible = active > 0;

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          aria-hidden
          className="pointer-events-none fixed inset-x-0 top-0 z-[100] h-[3px] origin-left bg-turmeric shadow-[0_0_14px_rgba(242,180,65,0.75)]"
          initial={reduce ? { scaleX: 1, opacity: 1 } : { scaleX: 0, opacity: 1 }}
          animate={reduce ? { scaleX: 1, opacity: 1 } : { scaleX: [0, 0.4, 0.7, 0.9], opacity: 1 }}
          exit={reduce ? { opacity: 0, transition: { duration: 0 } } : { scaleX: 1, opacity: 0, transition: { scaleX: { duration: 0.2 }, opacity: { duration: 0.25, delay: 0.15 } } }}
          transition={reduce ? { duration: 0 } : { duration: 8, ease: "easeOut", times: [0, 0.08, 0.35, 1] }}
        />
      )}
    </AnimatePresence>
  );
}
