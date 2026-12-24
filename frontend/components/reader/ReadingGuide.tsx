"use client";

import { useEffect, useRef } from "react";

/** Lines kept clear, and how far an arrow key moves the guide. */
const LINES = 3;

/**
 * A reading ruler: the page dims except for a few lines, which follow the
 * pointer or the up and down keys. On touch it rests and the text scrolls
 * through it.
 */
export function ReadingGuide({ onDark, arrows }: { onDark: boolean; arrows: boolean }) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current;
    const host = el?.parentElement;
    if (!el || !host) return;
    const lineOf = () => {
      const prose = host.querySelector(".reader-story-prose");
      return prose ? parseFloat(getComputedStyle(prose).lineHeight) || 36 : 36;
    };
    let y = host.clientHeight * 0.3;
    const place = (next: number) => {
      const half = (lineOf() * LINES) / 2;
      y = Math.min(host.clientHeight - half, Math.max(half, next));
      el.style.setProperty("--top", `${y - half}px`);
      el.style.setProperty("--bottom", `${y + half}px`);
    };
    place(y);
    const onMove = (e: PointerEvent) => {
      if (e.pointerType !== "touch") place(e.clientY - host.getBoundingClientRect().top);
    };
    const onKey = (e: KeyboardEvent) => {
      if (!arrows || (e.key !== "ArrowUp" && e.key !== "ArrowDown")) return;
      if ((e.target as HTMLElement | null)?.closest("input, textarea, select, [role='dialog'], [role='slider']")) return;
      e.preventDefault();
      place(y + (e.key === "ArrowDown" ? 1 : -1) * lineOf());
    };
    const ro = new ResizeObserver(() => place(y));
    ro.observe(host);
    host.addEventListener("pointermove", onMove);
    window.addEventListener("keydown", onKey);
    return () => {
      ro.disconnect();
      host.removeEventListener("pointermove", onMove);
      window.removeEventListener("keydown", onKey);
    };
  }, [arrows]);

  const shade = onDark ? "rgb(var(--shade)/0.78)" : "rgba(40,34,20,0.5)";
  return (
    <div
      ref={ref}
      aria-hidden
      className="pointer-events-none absolute inset-0 z-[15]"
      style={{ background: `linear-gradient(180deg, ${shade} var(--top), transparent var(--top), transparent var(--bottom), ${shade} var(--bottom))` }}
    />
  );
}
