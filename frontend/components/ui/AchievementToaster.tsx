"use client";

import { useEffect, useRef, useSyncExternalStore } from "react";
import toast from "react-hot-toast";
import { motion } from "framer-motion";
import { X } from "lucide-react";
import { useUiStore } from "@/stores/uiStore";
import { AchievementBadge } from "@/components/ui/Badge";

export default function AchievementToaster() {
  const achievements = useUiStore((s) => s.achievements);
  const toastedIds = useRef<Set<string> | null>(null);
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
            initial={{ x: 80, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: 80, opacity: 0 }}
            className={`relative flex items-center gap-3 rounded-2xl border-2 border-saffron/30 bg-white pr-9 px-4 py-3 shadow-sticker-lg ${
              t.visible ? "" : "opacity-50"
            }`}
          >
            <AchievementBadge achievement={a.id} size="sm" />
            <div className="pl-2">
              <p className="text-xs font-bold uppercase tracking-wider text-saffron">Achievement unlocked!</p>
              <p className="text-sm font-extrabold text-ink font-baloo">Nice work, reader!</p>
            </div>
            <button
              onClick={() => toast.dismiss(t.id)}
              className="absolute top-2 right-2 grid h-6 w-6 place-items-center rounded-full text-ink-soft/50 hover:bg-stone-100 hover:text-ink transition"
              aria-label="Dismiss achievement notification"
            >
              <X size={14} />
            </button>
          </motion.div>
        ),
        { duration: 4500 },
      );
    }
  }, [achievements, hydrated]);

  return null;
}
