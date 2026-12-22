"use client";

import { useEffect, useRef, useSyncExternalStore } from "react";
import toast from "react-hot-toast";
import { motion, useReducedMotion } from "framer-motion";
import { X } from "lucide-react";
import { usePathname } from "next/navigation";
import { useNoticePending } from "@/components/legal/FirstStoryFictionNotice";
import { isReaderPath } from "@/lib/utils";
import { useUiStore } from "@/stores/uiStore";
import { ACHIEVEMENTS, AchievementBadge } from "@/components/ui/Badge";

export default function AchievementToaster() {
  const achievements = useUiStore((s) => s.achievements);
  const toastedIds = useRef<Set<string> | null>(null);
  const reduceMotion = useReducedMotion();
  // On a phone the toast would land on the notice's only button.
  const noticePending = useNoticePending();
  const waiting = isReaderPath(usePathname()) && noticePending;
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
    if (waiting) return;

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
            className="on-dark relative flex w-[min(24rem,calc(100vw-2rem))] items-center gap-4 rounded-[var(--radius-card)] border border-tint/15 bg-paper py-3.5 pl-4 pr-12 text-ink shadow-float"
          >
            <AchievementBadge achievement={a.id} size="sm" showLabel={false} />
            <div className="min-w-0">
              <p className="hud-label text-ink-soft">Achievement unlocked</p>
              <p className="mt-1 font-display text-[1.15rem] font-semibold leading-tight tracking-[-0.01em]">
                {ACHIEVEMENTS[a.id].label}
              </p>
              <p className="mt-0.5 text-[0.95rem] text-ink-soft">Added to your reading page.</p>
            </div>
            <button
              onClick={() => toast.dismiss(t.id)}
              className="absolute right-1.5 top-1.5 grid size-11 place-items-center rounded-full text-ink-soft transition hover:bg-tint/10 hover:text-ink"
              aria-label="Dismiss achievement notification"
            >
              <X className="size-4" />
            </button>
          </motion.div>
        ),
        { duration: 4500 },
      );
    }
  }, [achievements, hydrated, reduceMotion, waiting]);

  return null;
}
