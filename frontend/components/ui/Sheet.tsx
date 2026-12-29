"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { AnimatePresence, motion, useDragControls } from "framer-motion";
import { X } from "lucide-react";
import { useSay } from "@/stores/languageStore";

/** Pulled down this far, or flicked, a sheet goes away. */
export const PULLED_AWAY = 90;
export const FLICKED_AWAY = 500;

/** A panel that rises from the foot of a phone and is pulled down to close. */
export function Sheet({ open, onClose, title, children }: { open: boolean; onClose: () => void; title: string; children: ReactNode }) {
  if (typeof document === "undefined") return null;
  return createPortal(<AnimatePresence>{open ? <Panel key="sheet" onClose={onClose} title={title}>{children}</Panel> : null}</AnimatePresence>, document.body);
}

function Panel({ onClose, title, children }: { onClose: () => void; title: string; children: ReactNode }) {
  const say = useSay();
  const panel = useRef<HTMLDivElement>(null);
  const drag = useDragControls();

  useEffect(() => {
    const before = document.activeElement as HTMLElement | null;
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    panel.current?.focus({ preventScroll: true });
    return () => {
      document.body.style.overflow = overflow;
      before?.focus({ preventScroll: true });
    };
  }, []);

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Escape") return onClose();
    if (e.key !== "Tab" || !panel.current) return;
    const stops = panel.current.querySelectorAll<HTMLElement>("a[href], button:not([disabled])");
    const first = stops[0];
    const last = stops[stops.length - 1];
    if (e.shiftKey && (document.activeElement === first || document.activeElement === panel.current)) {
      e.preventDefault();
      last?.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first?.focus();
    }
  };

  return (
    <div className="fixed inset-0 z-[85]">
      <motion.div
        className="absolute inset-0 bg-[rgb(7_10_31/0.5)]"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        onClick={onClose}
        aria-hidden
      />
      <motion.div
        ref={panel}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        tabIndex={-1}
        onKeyDown={onKeyDown}
        initial={{ y: "100%" }}
        animate={{ y: 0 }}
        exit={{ y: "100%" }}
        transition={{ duration: 0.34, ease: [0.22, 1, 0.36, 1] }}
        drag="y"
        dragControls={drag}
        dragListener={false}
        dragConstraints={{ top: 0, bottom: 0 }}
        dragElastic={{ top: 0, bottom: 0.9 }}
        onDragEnd={(_, info) => {
          if (info.offset.y > PULLED_AWAY || info.velocity.y > FLICKED_AWAY) onClose();
        }}
        className="on-dark absolute inset-x-0 bottom-0 flex max-h-[86svh] flex-col rounded-t-[1.75rem] bg-paper text-ink shadow-float outline-none"
      >
        <div className="shrink-0 touch-none px-5 pb-3 pt-2.5" onPointerDown={(e) => drag.start(e)}>
          <span className="mx-auto block h-1.5 w-11 rounded-full bg-tint/25" aria-hidden />
          <div className="mt-2 flex items-center justify-between gap-4">
            <h2 className="font-display text-[1.375rem] font-semibold leading-tight">{title}</h2>
            <button type="button" onClick={onClose} onPointerDown={(e) => e.stopPropagation()} aria-label={say("Close")} className="-mr-2 grid size-11 shrink-0 place-items-center rounded-full">
              <X className="size-6" aria-hidden />
            </button>
          </div>
        </div>
        <div className="min-h-0 overflow-y-auto overscroll-contain px-5 pb-[max(1.5rem,env(safe-area-inset-bottom))]">{children}</div>
      </motion.div>
    </div>
  );
}
