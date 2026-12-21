"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { BookOpenCheck, ExternalLink, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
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
  const dialogRef = useRef<HTMLElement>(null);
  // Captured before opening: autoFocus moves focus into the dialog during
  // commit, before any effect could read what was focused.
  const restoreFocusRef = useRef<HTMLElement | null>(null);
  const reduceMotion = useReducedMotion();
  const isAuthRoute = pathname.startsWith("/auth/");
  const open = Boolean(user && openForUid === user.uid && !isAuthRoute);

  useEffect(() => {
    if (!initialized || !user || isAuthRoute) {
      return;
    }

    let active = true;
    const rememberFocus = () => {
      restoreFocusRef.current = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    };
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
          rememberFocus();
          setOpenForUid(user.uid);
        }
      } catch (noticeError) {
        console.error("Failed to check fiction notice acknowledgement", noticeError);
        if (active) {
          rememberFocus();
          setOpenForUid(user.uid);
        }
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
      restoreFocusRef.current?.focus();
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

  // Consent gate: there is deliberately no Escape or backdrop dismissal, since
  // closing without acknowledging would only bring the notice back next visit.
  // Tab is kept inside the dialog instead.
  const trapFocus = (event: React.KeyboardEvent<HTMLElement>) => {
    event.stopPropagation();
    if (event.key !== "Tab" || !dialogRef.current) return;
    const focusable = Array.from(
      dialogRef.current.querySelectorAll<HTMLElement>('a[href], button:not([disabled])'),
    );
    if (focusable.length === 0) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  };

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          className="fixed inset-0 z-[200] overflow-y-auto overscroll-contain bg-indigo-night/80 backdrop-blur-md"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: reduceMotion ? 0 : 0.2 }}
          role="presentation"
        >
          <div className="flex min-h-full items-end justify-center p-3 sm:items-center sm:p-6">
            <motion.section
              ref={dialogRef}
              role="dialog"
              aria-modal="true"
              aria-labelledby="fiction-notice-title"
              aria-describedby="fiction-notice-description"
              initial={reduceMotion ? false : { opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              exit={reduceMotion ? { opacity: 0 } : { opacity: 0, y: 8 }}
              transition={{ duration: reduceMotion ? 0 : 0.24, ease: [0.22, 1, 0.36, 1] }}
              onKeyDown={trapFocus}
              className="on-dark w-full max-w-[36rem] overflow-hidden rounded-[var(--radius-card)] border border-white/15 bg-paper shadow-float"
            >
              <div className="relative flex items-start gap-4 overflow-hidden border-b border-white/10 bg-[radial-gradient(120%_140%_at_0%_0%,rgba(242,180,65,0.2),transparent_60%),linear-gradient(180deg,#24232B,#1A191F)] px-5 py-5 text-on-dark sm:px-8 sm:py-6">
                <BookOpenCheck className="mt-1 size-7 shrink-0 text-turmeric" strokeWidth={2} aria-hidden />
                <div>
                  <h2
                    id="fiction-notice-title"
                    className="font-display text-[1.6rem] font-bold leading-tight tracking-[-0.015em] text-on-dark sm:text-[1.85rem]"
                  >
                    A note before the story begins
                  </h2>
                  <p className="mt-1 text-[0.95rem] text-on-dark-soft">
                    Read, imagine, enjoy — and remember that a story is not a history book.
                  </p>
                </div>
              </div>

              <div className="px-5 py-6 sm:px-8 sm:py-7">
                <div id="fiction-notice-description" className="max-w-[60ch] space-y-4 text-[1.0625rem] leading-relaxed text-ink">
                  <p>
                    The stories and illustrations on Indian Empires are{" "}
                    <strong className="font-semibold">AI-generated works of historical fiction</strong>. They are
                    inspired by real empires, places, and cultures, but characters, conversations, events, and
                    images may be invented, simplified, or inaccurate.
                  </p>
                  <p className="rounded-r-[var(--radius-control)] border-l-[3px] border-turmeric bg-turmeric-soft py-3 pl-4 pr-3 font-semibold">
                    Please do not treat these stories as historical facts or use them as a replacement for
                    textbooks, museums, libraries, or other trusted sources.
                  </p>
                </div>

                <div className="mt-7 flex flex-col-reverse gap-4 sm:flex-row sm:items-center sm:justify-between">
                  <Link
                    href="/disclaimer/"
                    target="_blank"
                    rel="noopener"
                    className="inline-flex min-h-11 items-center justify-center gap-1.5 rounded-md font-semibold text-ink underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink sm:justify-start"
                  >
                    Read the full disclaimer
                    <ExternalLink className="size-4" aria-hidden />
                    <span className="sr-only">(opens in a new tab)</span>
                  </Link>
                  <Button type="button" size="lg" autoFocus onClick={acknowledge} disabled={saving} className="disabled:cursor-wait">
                    {saving && <Loader2 className="size-5 animate-spin" aria-hidden />}
                    {saving ? "Saving" : "I understand, start reading"}
                  </Button>
                </div>
              </div>
            </motion.section>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
