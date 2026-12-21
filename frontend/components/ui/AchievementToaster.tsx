"use client";

import { useEffect, useRef, useSyncExternalStore } from "react";
import toast from "react-hot-toast";
import { motion, useReducedMotion } from "framer-motion";
import { X } from "lucide-react";
import { useUiStore } from "@/stores/uiStore";
import { ACHIEVEMENTS, AchievementBadge } from "@/components/ui/Badge";

export default function AchievementToaster() {
  const achievements = useUiStore((s) => s.achievements);
  const toastedIds = useRef<Set<string> | null>(null);
  const reduceMotion = useReducedMotion();
  const hydrated = useSyncExternalStore(
    (notify) => {
      const stopHydrating = useUiStore.persist.onHydrate(notify);
      const stopHydrated = useUiStore.persist.onFinishHydration(notify);
      return () => {
        stopHydrating();
        stopHydrated();
      };
    },
    () => useUiStore.persist.hasHydrated(),
    () => false,
  );

  useEffect(() => {
    if (!hydrated) return;

    if (toastedIds.current === null) {
      toastedIds.current = new Set(achievements.map((a) => a.id));
      return;
    }

    for (const a of achievements) {
      if (toastedIds.current.has(a.id)) continue;
      toastedIds.current.add(a.id);
      toast.custom(
        (t) => (
          <motion.div
            role="status"
            initial={reduceMotion ? false : { y: -8, opacity: 0 }}
            animate={{ y: t.visible || reduceMotion ? 0 : -8, opacity: t.visible ? 1 : 0 }}
            transition={{ duration: reduceMotion ? 0 : 0.25, ease: [0.22, 1, 0.36, 1] }}
            className="on-dark relative flex w-[min(24rem,calc(100vw-2rem))] items-center gap-4 overflow-hidden rounded-[var(--radius-card)] border border-white/15 bg-[linear-gradient(100deg,rgba(59,44,12,0.96),rgba(18,17,22,0.96)_55%)] py-3.5 pl-4 pr-12 text-ink shadow-float backdrop-blur-xl"
          >
            {/* Gold edge: the one "you earned this" accent. */}
            <span className="absolute inset-y-0 left-0 w-1 bg-turmeric" aria-hidden />
            <AchievementBadge achievement={a.id} size="sm" showLabel={false} />
            <div className="min-w-0">
              <p className="hud-label text-turmeric">Achievement unlocked</p>
              <p className="mt-1 font-display text-[1.15rem] font-semibold leading-tight tracking-[-0.01em]">
                {ACHIEVEMENTS[a.id].label}
              </p>
              <p className="mt-0.5 text-[0.95rem] text-ink-soft">Added to your reading page.</p>
            </div>
            <button
              onClick={() => toast.dismiss(t.id)}
              className="absolute right-1.5 top-1.5 grid size-11 place-items-center rounded-full text-ink-soft transition hover:bg-white/10 hover:text-ink"
              aria-label="Dismiss achievement notification"
            >
              <X className="size-4" />
            </button>
          </motion.div>
        ),
        { duration: 4500 },
      );
    }
  }, [achievements, hydrated, reduceMotion]);

  return null;
}
