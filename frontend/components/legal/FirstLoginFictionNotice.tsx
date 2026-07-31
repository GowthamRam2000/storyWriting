"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import { BookOpenCheck, ExternalLink, Loader2, Sparkles } from "lucide-react";
import {
  acknowledgeCurrentFictionNotice,
  FICTION_NOTICE_VERSION,
  hasAcknowledgedCurrentFictionNotice,
} from "@/lib/user-consent";
import { useAuthStore } from "@/stores/authStore";

const storageKey = (uid: string) =>
  `indian-empires-fiction-notice:${uid}:${FICTION_NOTICE_VERSION}`;

export default function FirstLoginFictionNotice() {
  const user = useAuthStore((state) => state.user);
  const initialized = useAuthStore((state) => state.initialized);
  const pathname = usePathname();
  const [openForUid, setOpenForUid] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const isAuthRoute = pathname.startsWith("/auth/");
  const open = Boolean(user && openForUid === user.uid && !isAuthRoute);

  useEffect(() => {
    if (!initialized || !user || isAuthRoute) {
      return;
    }

    let active = true;
    const checkNotice = async () => {
      if (window.localStorage.getItem(storageKey(user.uid)) === "acknowledged") {
        return;
      }

      try {
        const acknowledged = await hasAcknowledgedCurrentFictionNotice(user.uid);
        if (!active) return;
        if (acknowledged) {
          window.localStorage.setItem(storageKey(user.uid), "acknowledged");
        } else {
          setOpenForUid(user.uid);
        }
      } catch (noticeError) {
        console.error("Failed to check fiction notice acknowledgement", noticeError);
        if (active) setOpenForUid(user.uid);
      }
    };

    void checkNotice();
    return () => {
      active = false;
    };
  }, [initialized, isAuthRoute, user]);

  useEffect(() => {
    if (!open) return;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = previousOverflow;
    };
  }, [open]);

  const acknowledge = async () => {
    if (!user || saving) return;
    setSaving(true);
    try {
      await acknowledgeCurrentFictionNotice(user.uid);
    } catch (noticeError) {
      console.warn(
        "Fiction notice acknowledgement was saved on this device only",
        noticeError,
      );
    } finally {
      window.localStorage.setItem(storageKey(user.uid), "acknowledged");
      setOpenForUid(null);
      setSaving(false);
    }
  };

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          className="fixed inset-0 z-[200] flex items-end justify-center overflow-y-auto bg-indiaNavy/55 p-3 backdrop-blur-sm sm:items-center sm:p-6"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          role="presentation"
        >
          <motion.section
            role="dialog"
            aria-modal="true"
            aria-labelledby="fiction-notice-title"
            aria-describedby="fiction-notice-description"
            initial={{ opacity: 0, y: 32, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.98 }}
            transition={{ type: "spring", stiffness: 300, damping: 28 }}
            onKeyDown={(event) => event.stopPropagation()}
            className="relative w-full max-w-lg overflow-hidden rounded-card border-2 border-white/80 bg-white shadow-sticker-lg"
          >
            <div className="relative overflow-hidden border-b-2 border-saffron/20 bg-[#FFF4D8] px-5 py-6 text-center sm:px-8 sm:py-7">
              <motion.div
                aria-hidden="true"
                className="absolute left-7 top-5 text-saffron/40"
                animate={{ rotate: [0, 8, -5, 0], scale: [1, 1.08, 1] }}
                transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
              >
                <Sparkles size={26} />
              </motion.div>
              <div className="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full border-2 border-saffron/25 bg-white text-saffron shadow-sticker">
                <BookOpenCheck size={29} strokeWidth={2.2} />
              </div>
              <h2 id="fiction-notice-title" className="font-baloo text-2xl font-extrabold text-indiaNavy sm:text-3xl">
                A note before the story begins
              </h2>
              <p className="mt-1 font-baloo text-sm font-semibold text-ink-soft">
                Read, imagine, enjoy — and remember that a story is not a history book.
              </p>
            </div>

            <div className="space-y-5 px-5 py-5 sm:px-8 sm:py-6">
              <div id="fiction-notice-description" className="space-y-3 text-sm leading-relaxed text-ink sm:text-base">
                <p>
                  The stories and illustrations on Indian Empires are <strong>AI-generated works of historical fiction</strong>.
                  They are inspired by real empires, places, and cultures, but characters, conversations,
                  events, and images may be invented, simplified, or inaccurate.
                </p>
                <p className="rounded-lg border border-saffron/25 bg-cream px-4 py-3 font-semibold">
                  Please do not treat these stories as historical facts or use them as a replacement for
                  textbooks, museums, libraries, or other trusted sources.
                </p>
              </div>

              <div className="flex flex-col-reverse gap-3 sm:flex-row sm:items-center sm:justify-between">
                <Link
                  href="/disclaimer/"
                  target="_blank"
                  className="inline-flex items-center justify-center gap-1.5 rounded-lg px-3 py-2 text-sm font-bold text-indiaNavy transition hover:bg-cream focus-visible:outline-none focus-visible:ring-4 focus-visible:ring-saffron/30"
                >
                  Read the full disclaimer
                  <ExternalLink size={15} aria-hidden="true" />
                </Link>
                <motion.button
                  type="button"
                  autoFocus
                  whileTap={{ scale: 0.97 }}
                  onClick={acknowledge}
                  disabled={saving}
                  className="inline-flex min-h-11 items-center justify-center gap-2 rounded-lg bg-indiaNavy px-5 py-2.5 font-baloo text-sm font-bold text-white shadow-sticker transition hover:bg-indiaNavy/90 focus-visible:outline-none focus-visible:ring-4 focus-visible:ring-saffron/40 disabled:cursor-wait disabled:opacity-65"
                >
                  {saving && <Loader2 size={17} className="animate-spin" aria-hidden="true" />}
                  {saving ? "Saving..." : "I understand — start reading"}
                </motion.button>
              </div>
            </div>
          </motion.section>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
