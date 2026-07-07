"use client";

import { create } from "zustand";
import { AnimatePresence, motion } from "framer-motion";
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

export default function NavigationProgress() {
  const active = useNavigationProgress((s) => s.active);
  const visible = active > 0;

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          aria-hidden
          className="fixed left-0 top-0 z-[100] h-[3px] w-full origin-left bg-gradient-to-r from-saffron via-[#E68A2E] to-indiaGreen"
          initial={{ scaleX: 0, opacity: 0.9 }}
          animate={{ scaleX: [0, 0.3, 0.6, 0.85], opacity: 1 }}
          exit={{ scaleX: 1, opacity: 0 }}
          transition={{
            duration: 1.2,
            ease: [0.22, 1, 0.36, 1],
            times: [0, 0.3, 0.7, 1],
          }}
          style={{ transformOrigin: "left" }}
        />
      )}
    </AnimatePresence>
  );
}