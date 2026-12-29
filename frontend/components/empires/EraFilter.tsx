"use client";

import { cn } from "@/lib/utils";
import { ERA_BANDS, ERA_CLASSES, type EraBand } from "@/lib/empires";
import { useSay } from "@/stores/languageStore";

const chip =
  "inline-flex h-11 items-center gap-2 rounded-full border px-4 text-[0.95rem] font-semibold transition-[color,background-color,border-color,translate,scale] duration-200 ease-page active:scale-95 motion-safe:hover:-translate-y-0.5";

/**
 * Era chips for the library. Each era chip carries its colour: a dot at rest,
 * the full fill when chosen. "All" takes the gold of the one selected thing.
 */
export function EraFilter({
  value,
  onChange,
}: {
  value: EraBand | null;
  onChange: (era: EraBand | null) => void;
}) {
  const say = useSay();
  return (
    <div role="group" aria-label={say("Filter by era")} className="flex flex-wrap gap-2">
      <button
        type="button"
        aria-pressed={value === null}
        onClick={() => onChange(null)}
        className={cn(
          chip,
          value === null
            ? "border-turmeric bg-turmeric text-on-gold"
            : "border-tint/15 bg-paper/70 text-ink backdrop-blur-sm hover:border-tint/35",
        )}
      >
        {say("All")}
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
            className={cn(
              chip,
              active
                ? cn(classes.fill, "border-transparent")
                : "border-tint/15 bg-paper/70 text-ink backdrop-blur-sm hover:border-tint/35",
            )}
          >
            <span className={cn("size-2.5 rounded-full", active ? "bg-white" : classes.dot)} aria-hidden />
            {say(band.label)}
          </button>
        );
      })}
    </div>
  );
}
