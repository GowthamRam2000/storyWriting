"use client";

import { useEffect, useRef, useSyncExternalStore } from "react";
import Link from "next/link";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { BookOpenCheck, ExternalLink } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useSay } from "@/stores/languageStore";
import { FICTION_NOTICE_VERSION } from "@/lib/user-consent";

const STORAGE_KEY = `indian-empires-fiction-notice:${FICTION_NOTICE_VERSION}`;

// Holds the answer for this visit when the browser refuses to store it.
let readThisVisit = false;
const listeners = new Set<() => void>();

function subscribe(onChange: () => void) {
  listeners.add(onChange);
  return () => listeners.delete(onChange);
}

function hasRead(): boolean {
  if (readThisVisit) return true;
  try {
    return window.localStorage.getItem(STORAGE_KEY) === "read";
  } catch {
    return false;
  }
}

/** True until this device has answered the notice. False on the server. */
export function useNoticePending(): boolean {
  return !useSyncExternalStore(subscribe, hasRead, () => true);
}

/** Shown once per device, before the first story, to every reader. */
export default function FirstStoryFictionNotice() {
  const say = useSay();
  const open = useNoticePending();
  const dialogRef = useRef<HTMLElement>(null);
  const reduceMotion = useReducedMotion();

  useEffect(() => {
    if (!open) return;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = previousOverflow;
    };
  }, [open]);

  const acknowledge = () => {
    readThisVisit = true;
    try {
      window.localStorage.setItem(STORAGE_KEY, "read");
    } catch {
      /* storage blocked: the notice returns next visit */
    }
    listeners.forEach((notify) => notify());
  };

  // There is deliberately no Escape or backdrop dismissal, since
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
              className="on-dark w-full max-w-[36rem] overflow-hidden rounded-[var(--radius-card)] border border-tint/15 bg-paper shadow-float"
            >
              <div className="relative flex items-start gap-4 overflow-hidden border-b border-tint/10 bg-[radial-gradient(120%_140%_at_0%_0%,rgba(255,182,39,0.2),transparent_60%),linear-gradient(180deg,var(--color-indigo-raised),var(--color-paper))] px-5 py-5 text-on-dark sm:px-8 sm:py-6">
                <BookOpenCheck className="mt-1 size-7 shrink-0 text-gold-ink" strokeWidth={2} aria-hidden />
                <div>
                  <h2
                    id="fiction-notice-title"
                    className="font-display text-[1.6rem] font-bold leading-tight tracking-[-0.015em] text-on-dark sm:text-[1.85rem]"
                  >
                    {say("A note before the story begins")}
                  </h2>
                  <p className="mt-1 text-[0.95rem] text-on-dark-soft">
                    {say("Read, imagine, enjoy — and remember that a story is not a history book.")}
                  </p>
                </div>
              </div>

              <div className="px-5 py-6 sm:px-8 sm:py-7">
                <div id="fiction-notice-description" className="max-w-[60ch] space-y-4 text-[1.0625rem] leading-relaxed text-ink">
                  <p>
                    {say("These stories and pictures are")}{" "}
                    <strong className="font-semibold">{say("historical fiction made with AI")}</strong>{say(". The empires are real. Many of the people, conversations and events are imagined, and some details may be wrong.")}
                  </p>
                  <p>
                    {say("They are told with respect. Nothing here is meant to insult any faith, community, region or person from history.")}
                  </p>
                  <p className="rounded-[var(--radius-control)] bg-tint/[0.07] px-4 py-3 font-semibold">
                    {say("Enjoy them as stories. For schoolwork or facts, check a history book, a museum or a library.")}
                  </p>
                </div>

                <div className="mt-7 flex flex-col-reverse gap-4 sm:flex-row sm:items-center sm:justify-between">
                  <Link
                    href="/disclaimer/"
                    target="_blank"
                    rel="noopener"
                    className="inline-flex min-h-11 items-center justify-center gap-1.5 rounded-md font-semibold text-ink underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink sm:justify-start"
                  >
                    {say("Read the full disclaimer")}
                    <ExternalLink className="size-4" aria-hidden />
                    <span className="sr-only">{say("(opens in a new tab)")}</span>
                  </Link>
                  <Button type="button" size="lg" autoFocus onClick={acknowledge}>
                    {say("Start reading")}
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
