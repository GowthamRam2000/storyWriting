"use client";

import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

const W = 360;
const H = 46;
/** A shallow arc: x runs with the story, y is the height of the sun. */
const point = (f: number) => ({ x: 14 + f * (W - 28), y: H - 12 - Math.sin(Math.PI * f) * 26 });

/**
 * The sun crosses the sky as the story is read and hands over to the moon at
 * the end. Every mark is a page, so the arc is also the way to jump.
 */
export function HourArc({
  page,
  total,
  fraction,
  onPage,
}: {
  /** 0-based. */
  page: number;
  total: number;
  /** Progress through the whole story, 0 to 1. */
  fraction: number;
  onPage: (page: number) => void;
}) {
  const say = useSay();
  const sun = point(Math.min(1, fraction));
  const night = fraction > 0.86;
  const path = Array.from({ length: 41 }, (_, i) => {
    const p = point(i / 40);
    return `${i ? "L" : "M"}${p.x.toFixed(1)} ${p.y.toFixed(1)}`;
  }).join("");

  return (
    <div className="relative shrink-0" style={{ width: W, height: H }}>
      <svg viewBox={`0 0 ${W} ${H}`} className="absolute inset-0 size-full overflow-visible" aria-hidden>
        <path d={path} fill="none" stroke="var(--color-ink-soft)" strokeOpacity="0.55" strokeWidth="1.5" strokeDasharray="1 5" strokeLinecap="round" />
        <path d={path} fill="none" stroke="var(--color-gold-ink)" strokeWidth="2.5" strokeLinecap="round" pathLength={1} strokeDasharray={`${Math.max(0.001, Math.min(1, fraction))} 1`} className="transition-[stroke-dasharray] duration-700 ease-page" />
      </svg>
      {Array.from({ length: total }, (_, i) => {
        const p = point(total > 1 ? i / total : 0);
        return (
          <button
            key={i}
            type="button"
            onClick={() => onPage(i)}
            aria-label={say("Go to part {0}", i + 1)}
            aria-current={i === page ? "page" : undefined}
            title={say("Part {0}", i + 1)}
            className="group absolute grid h-11 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full"
            style={{ left: p.x, top: p.y, width: Math.min(44, (W - 28) / total) }}
          >
            <span
              className={cn(
                "size-2 rounded-full transition-transform group-hover:scale-[1.8]",
                i <= page ? "bg-gold-ink" : "bg-ink-soft",
              )}
            />
          </button>
        );
      })}
      <span
        className="pointer-events-none absolute size-7 -translate-x-1/2 -translate-y-1/2 rounded-full transition-[left,top,background-color,box-shadow] duration-700 ease-page"
        style={{
          left: sun.x,
          top: sun.y,
          backgroundColor: night ? "#E6E9FF" : "#FFB627",
          boxShadow: night ? "inset -8px -2px 0 1px #8D95D6, 0 0 calc(26px * var(--glow)) calc(4px * var(--glow)) rgba(190,200,255,0.55)" : "0 0 calc(30px * var(--glow)) calc(8px * var(--glow)) rgba(255,182,39,0.6)",
        }}
        aria-hidden
      />
    </div>
  );
}
