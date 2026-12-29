"use client";

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import toast from "react-hot-toast";
import { motion, useReducedMotion } from "framer-motion";
import { X } from "lucide-react";
import { usePathname } from "next/navigation";
import { useNoticePending } from "@/components/legal/FirstStoryFictionNotice";
import { usePhone } from "@/hooks/usePhone";
import { cn, isReaderPath } from "@/lib/utils";
import { useUiStore } from "@/stores/uiStore";
import { ACHIEVEMENTS, AchievementBadge } from "@/components/ui/Badge";
import { useSay } from "@/stores/languageStore";

/** Long enough for a story's opening to play without a card sliding over it. */
const AFTER_OPENING_MS = 7000;

export default function AchievementToaster() {
  const say = useSay();
  const achievements = useUiStore((s) => s.achievements);
  const toastedIds = useRef<Set<string> | null>(null);
  const reduceMotion = useReducedMotion();
  // In a story it waits: on a phone it would land on the notice's only button,
  // and after that it would cover the painting as it comes to life.
  const noticePending = useNoticePending();
  const path = usePathname();
  const inStory = isReaderPath(path);
  const [openedPath, setOpenedPath] = useState<string | null>(null);
  useEffect(() => {
    if (!inStory || noticePending) return;
    const timer = setTimeout(() => setOpenedPath(path), AFTER_OPENING_MS);
    return () => clearTimeout(timer);
  }, [inStory, noticePending, path]);
  // A phone has no margin to show it in, so there it waits for the story to be put down.
  const phone = usePhone();
  const waiting = inStory && (phone || openedPath !== path);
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
            className={cn(
              inStory && "mt-14",
              "on-dark relative flex w-[min(24rem,calc(100vw-2rem))] items-center gap-4 rounded-[var(--radius-card)] border border-tint/15 bg-paper py-3.5 pl-4 pr-12 text-ink shadow-float",
            )}
          >
            <AchievementBadge achievement={a.id} size="sm" showLabel={false} />
            <div className="min-w-0">
              <p className="hud-label text-ink-soft">{say("Achievement unlocked")}</p>
              <p className="mt-1 font-display text-[1.15rem] font-semibold leading-tight tracking-[-0.01em]">
                {say(ACHIEVEMENTS[a.id].label)}
              </p>
              <p className="mt-0.5 text-[0.95rem] text-ink-soft">{say("Added to your reading page.")}</p>
            </div>
            <button
              onClick={() => toast.dismiss(t.id)}
              className="absolute right-1.5 top-1.5 grid size-11 place-items-center rounded-full text-ink-soft transition hover:bg-tint/10 hover:text-ink"
              aria-label={say("Dismiss achievement notification")}
            >
              <X className="size-4" />
            </button>
          </motion.div>
        ),
        // In a story the way in is at the foot of the screen, so the card comes in under the toolbar.
        inStory ? { duration: 4500, position: "top-center" } : { duration: 4500 },
      );
    }
  }, [achievements, hydrated, reduceMotion, waiting, inStory, say]);

  return null;
}
