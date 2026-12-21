"use client";

import Image from "next/image";
import Link from "next/link";
import { useTilt } from "@/components/fx/useTilt";
import { BookOpen, Hourglass } from "lucide-react";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { prefetchEmpireDetail } from "@/lib/api";
import { cn } from "@/lib/utils";
import { ERA_CLASSES, eraBand } from "@/lib/empires";

/**
 * A world-select tile: the empire's painting as 16:10 key art, its name over a
 * floor scrim. Empires still waiting on stories keep their tile, dimmed and
 * labelled, so the timeline reads as complete.
 */
export function EmpireCard({
  empire,
  priority = false,
  sizes = "(min-width: 2400px) 18vw, (min-width: 1800px) 23vw, (min-width: 1024px) 30vw, (min-width: 640px) 46vw, 92vw",
}: {
  empire: LiveEmpire;
  priority?: boolean;
  sizes?: string;
}) {
  const soon = empire.status === "soon";
  const count = empire.liveStoryCount;
  const band = eraBand(empire.timePeriod);

  const handlePrefetch = soon ? undefined : () => prefetchEmpireDetail(empire.id);

  const tilt = useTilt<HTMLAnchorElement>();
  return (
    <Link
      href={`/empires/${empire.id}/`}
      onMouseEnter={handlePrefetch}
      onFocus={handlePrefetch}
      {...tilt}
      className={cn(
        "group relative isolate flex aspect-[16/10] min-h-[13.5rem] w-full flex-col justify-end overflow-hidden rounded-[0.875rem] bg-indigo-raised transition-[box-shadow,transform] duration-300 ease-page hover:shadow-select focus-visible:shadow-select focus-visible:outline-none motion-safe:hover:-translate-y-1 motion-safe:focus-visible:-translate-y-1",
        soon ? "border border-dashed border-white/20" : "ring-1 ring-white/10",
      )}
    >
      <span className="absolute inset-0 -z-10" aria-hidden>
        {empire.imageUrl ? (
          <Image
            src={empire.imageUrl}
            alt=""
            fill
            sizes={sizes}
            priority={priority}
            className={cn(
              "object-cover object-[center_35%] transition-[transform,opacity,filter] duration-700 ease-page group-hover:scale-[1.04] group-focus-visible:scale-[1.04]",
              soon && "opacity-40 saturate-[0.3] group-hover:opacity-60 group-focus-visible:opacity-60",
            )}
          />
        ) : null}
        <span className="absolute inset-0 bg-[linear-gradient(180deg,rgba(6,6,8,0.3)_0%,transparent_26%,rgba(6,6,8,0.78)_62%,rgba(6,6,8,0.95)_100%)]" />
        {/* The empire's colour as a low glow on the floor, never as text. */}
        <span
          className="absolute -bottom-1/2 -left-1/4 size-[90%] rounded-full opacity-0 blur-[60px] transition-opacity duration-500 group-hover:opacity-35 group-focus-visible:opacity-35"
          style={{ backgroundColor: empire.color || "#F2B441" }}
        />
      </span>

      <span
        className={cn(
          "absolute right-3 top-3 inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-sm font-semibold backdrop-blur-sm sm:right-4 sm:top-4",
          soon ? "border-white/15 bg-indigo-night/70 text-on-dark-soft" : "border-white/15 bg-indigo-night/60 text-on-dark",
        )}
      >
        {soon ? (
          <>
            <Hourglass className="size-3.5" aria-hidden />
            Stories on the way
          </>
        ) : (
          <>
            <BookOpen className="size-3.5 text-turmeric" aria-hidden />
            {count} {count === 1 ? "story" : "stories"}
          </>
        )}
      </span>

      <span className="relative block p-4 sm:p-5 3xl:p-6">
        <span className="flex items-center gap-2">
          {band ? <span className={cn("size-2 shrink-0 rounded-full", ERA_CLASSES[band].dot)} aria-hidden /> : null}
          <span className="hud-label truncate text-on-dark-soft">{empire.timePeriod}</span>
        </span>
        <h3
          className={cn(
            "mt-2 font-display text-[1.5rem] font-bold leading-[1.05] tracking-[-0.015em] 3xl:text-[1.75rem]",
            soon ? "text-on-dark/85" : "text-on-dark",
          )}
        >
          {empire.name}
        </h3>
        <span className="mt-1.5 block truncate text-[0.95rem] text-on-dark-soft">{empire.region}</span>
      </span>
    </Link>
  );
}
