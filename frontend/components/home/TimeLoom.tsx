"use client";

import { useMemo, useRef } from "react";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { formatYear, parseEra } from "@/lib/empires";
import { emblemInk } from "@/lib/geo";
import { FIRST_YEAR, FOLD_YEAR, LAST_YEAR, trackOf, yearAt } from "@/stores/voyageStore";
import type { Empire } from "@/types";
import { cn } from "@/lib/utils";

const at = (year: number) => trackOf(year) * 100;
const TICKS = [-2500, -500, 0, 500, 1000, 1500];

/**
 * Time as a loom: every empire is a thread as long as its rule, packed into as
 * few rows as they fit. The whole strip is one slider, so a thumb, a mouse, the
 * arrow keys or a controller all pull the same handle.
 */
export function TimeLoom({
  empires,
  year,
  selectedId,
  onYear,
}: {
  empires: Empire[];
  year: number;
  selectedId: string | null;
  onYear: (year: number) => void;
}) {
  const ref = useRef<HTMLDivElement>(null);

  const { threads, rows } = useMemo(() => {
    const ends: number[] = [];
    const placed = empires.flatMap((empire) => {
      const era = parseEra(empire.timePeriod);
      if (!era) return [];
      const start = Math.max(era.start, FIRST_YEAR);
      const end = Math.min(era.end, LAST_YEAR);
      let row = ends.findIndex((e) => e + 18 < start);
      if (row === -1) row = ends.length;
      ends[row] = end;
      return [{ empire, start, end, row }];
    });
    return { threads: placed, rows: ends.length };
  }, [empires]);

  const yearFrom = (clientX: number) => {
    const box = ref.current!.getBoundingClientRect();
    return yearAt(Math.min(1, Math.max(0, (clientX - box.left) / box.width)));
  };

  const onKeyDown = (e: React.KeyboardEvent) => {
    const step = e.shiftKey ? 1 : 10;
    const next: Record<string, number> = {
      ArrowRight: year + step,
      ArrowUp: year + step,
      ArrowLeft: year - step,
      ArrowDown: year - step,
      PageUp: year + 100,
      PageDown: year - 100,
      Home: FIRST_YEAR,
      End: LAST_YEAR,
    };
    if (!(e.key in next)) return;
    e.preventDefault();
    onYear(next[e.key]);
  };

  return (
    <div className="select-none">
      <div
        ref={ref}
        role="slider"
        tabIndex={0}
        aria-label="Year"
        aria-valuemin={FIRST_YEAR}
        aria-valuemax={LAST_YEAR}
        aria-valuenow={year}
        aria-valuetext={year < 0 ? formatYear(year) : `${year} CE`}
        onKeyDown={onKeyDown}
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId);
          onYear(yearFrom(e.clientX));
        }}
        onPointerMove={(e) => {
          if (e.currentTarget.hasPointerCapture(e.pointerId)) onYear(yearFrom(e.clientX));
        }}
        className="relative cursor-ew-resize touch-pan-y rounded-lg py-2 [--row:0.8rem] sm:[--row:1.05rem] [@media(max-height:520px)]:[--row:0.5rem]"
      >
        <div className="relative" style={{ height: `calc(${rows} * var(--row))` }}>
          {threads.map(({ empire, start, end, row }) => {
            const ruling = year >= start && year <= end;
            const light = emblemInk(empire.color);
            return (
              <span
                key={empire.id}
                className={cn(
                  "absolute flex items-center rounded-full transition-[opacity,box-shadow] duration-300",
                  ruling ? "opacity-100" : "opacity-45",
                )}
                style={{
                  left: `${at(start)}%`,
                  width: `${at(end) - at(start)}%`,
                  top: `calc(${row} * var(--row))`,
                  height: "calc(var(--row) - 4px)",
                  // Woven, not flat: fine cross-threads over the colour.
                  background: `repeating-linear-gradient(90deg, rgb(7 10 31 / 0.22) 0 1px, transparent 1px 4px), ${light}`,
                  boxShadow: ruling ? `0 0 calc(${empire.id === selectedId ? 22 : 12}px * var(--glow)) ${light}` : undefined,
                  outline: empire.id === selectedId && ruling ? "2px solid var(--color-ink)" : undefined,
                }}
              >
                {/* Already lived: the thread brightens up to the year you are in. */}
                {ruling ? (
                  <span
                    className="absolute inset-y-0 left-0 rounded-full bg-tint/45 light:hidden"
                    style={{ width: `${((at(year) - at(start)) / Math.max(0.01, at(end) - at(start))) * 100}%` }}
                  />
                ) : null}
              </span>
            );
          })}
        </div>

        {/* The fold: years before this are drawn closer together. */}
        <span className="pointer-events-none absolute inset-y-0 border-l-2 border-dotted border-tint/30" style={{ left: `${at(FOLD_YEAR)}%` }} aria-hidden />

        {/* The shuttle */}
        <span className="pointer-events-none absolute inset-y-0 w-0" style={{ left: `${at(year)}%` }}>
          <span className="absolute inset-y-0 -left-px w-0.5 bg-turmeric light:bg-ink shadow-[0_0_16px_2px_rgba(255,182,39,0.7)] light:shadow-none" />
          <span className="absolute -top-2.5 left-0 grid size-7 -translate-x-1/2 place-items-center rounded-full bg-turmeric text-on-gold shadow-[0_0_24px_rgba(255,182,39,0.8)] light:shadow-none light:ring-2 light:ring-ink">
            <EmpireEmblem id={selectedId ?? ""} className="size-[1.15rem]" />
          </span>
        </span>
      </div>

      <div className="relative mt-1 h-6 text-sm font-medium text-on-dark sm:text-[1rem]" aria-hidden>
        {TICKS.map((t) => (
          <span key={t} className={cn("absolute tabular-nums", t < FOLD_YEAR ? "max-sm:hidden" : "-translate-x-1/2")} style={{ left: `${at(t)}%` }}>
            {t === 0 ? "1 CE" : formatYear(t)}
          </span>
        ))}
      </div>
    </div>
  );
}
