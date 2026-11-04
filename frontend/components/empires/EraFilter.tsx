"use client";

import { cn } from "@/lib/utils";
import { ERA_BANDS, ERA_CLASSES, type EraBand } from "@/lib/empires";

const chip =
  "inline-flex h-11 items-center gap-2 rounded-full px-4 text-[0.95rem] font-semibold transition-colors";

/**
 * Era chips for the library. Each chip carries its era's colour: a dot on the
 * soft tint at rest, the full fill when chosen. "All" is the indigo default.
 */
export function EraFilter({
  value,
  onChange,
}: {
  value: EraBand | null;
  onChange: (era: EraBand | null) => void;
}) {
  return (
    <div role="group" aria-label="Filter by era" className="flex flex-wrap gap-2">
      <button
        type="button"
        aria-pressed={value === null}
        onClick={() => onChange(null)}
        className={cn(
          chip,
          value === null
            ? "bg-indigo text-on-dark"
            : "border border-line bg-paper text-ink hover:border-ink-faint",
        )}
      >
        All
      </button>
      {ERA_BANDS.map((band) => {
        const active = value === band.id;
        const classes = ERA_CLASSES[band.id];
        return (
          <button
            key={band.id}
            type="button"
            aria-pressed={active}
            onClick={() => onChange(active ? null : band.id)}
            className={cn(chip, active ? classes.fill : cn(classes.soft, "hover:brightness-[0.97]"))}
          >
            <span
              className={cn("size-2.5 rounded-full", active ? "bg-white" : classes.dot)}
              aria-hidden
            />
            {band.label}
          </button>
        );
      })}
    </div>
  );
}
