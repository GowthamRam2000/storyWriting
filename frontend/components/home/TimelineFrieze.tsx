"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { motion, useReducedMotion } from "framer-motion";
import { ChevronLeft, ChevronRight } from "lucide-react";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { Button } from "@/components/ui/button";
import { ERA_BANDS, ERA_CLASSES, eraBand, type EraBand } from "@/lib/empires";
import { cn } from "@/lib/utils";

// The rail bleeds to the viewport's right edge, but its first tile must sit on
// the page-shell's content edge (shell width mirrors the page-shell utility).
const SHELL_OFFSET = "max((100% - clamp(64rem, 92vw, 160rem)) / 2, 0px)";

/**
 * All empires in founding order as painted arches on one rail, with the four
 * era bands drawn beneath the tiles they cover. Tiles and axis share one grid
 * so each era segment lines up with its tiles exactly and scrolls with them.
 */
export function TimelineFrieze({ empires }: { empires: LiveEmpire[] }) {
  const railRef = useRef<HTMLDivElement>(null);
  const [edges, setEdges] = useState({ start: true, end: false });
  const reduce = useReducedMotion();
  // Until live counts arrive every empire reads as "soon"; show the paintings
  // at full colour rather than greying the whole rail for a cold load.
  const known = empires.some((e) => e.status === "live");

  const segments = ERA_BANDS.map((band) => ({
    band,
    count: empires.filter((e) => eraBand(e.timePeriod) === band.id).length,
  })).filter((s) => s.count > 0);

  const updateEdges = useCallback(() => {
    const el = railRef.current;
    if (!el) return;
    setEdges({ start: el.scrollLeft <= 4, end: el.scrollLeft + el.clientWidth >= el.scrollWidth - 4 });
  }, []);

  useEffect(() => {
    updateEdges();
    window.addEventListener("resize", updateEdges);
    return () => window.removeEventListener("resize", updateEdges);
  }, [updateEdges, empires.length]);

  const page = (dir: 1 | -1) => {
    const el = railRef.current;
    if (!el) return;
    const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.scrollBy({ left: dir * el.clientWidth * 0.8, behavior: prefersReduced ? "auto" : "smooth" });
  };

  return (
    <section aria-labelledby="frieze-heading" className="pb-14 md:pb-20">
      <div className="page-shell flex items-end justify-between gap-6 px-4 sm:px-6">
        <div>
          <h2 id="frieze-heading" className="text-display-3 text-on-dark">
            Every empire, in order
          </h2>
          <p className="mt-2 max-w-[60ch] text-[1.0625rem] text-on-dark-soft">
            From the first Tamil kingdoms to the last years of the Sikh Empire. Pick a painting to open its shelf.
          </p>
        </div>
        <div className="hidden shrink-0 gap-2 sm:flex">
          <Button variant="outline-dark" size="icon" className="rounded-full" onClick={() => page(-1)} disabled={edges.start} aria-label="Earlier empires">
            <ChevronLeft className="size-5" aria-hidden />
          </Button>
          <Button variant="outline-dark" size="icon" className="rounded-full" onClick={() => page(1)} disabled={edges.end} aria-label="Later empires">
            <ChevronRight className="size-5" aria-hidden />
          </Button>
        </div>
      </div>

      <div className="relative mt-8">
        <div
          ref={railRef}
          tabIndex={0}
          role="region"
          aria-label="Timeline of empires, scrolls sideways"
          onScroll={updateEdges}
          className="scrollbar-none snap-x snap-mandatory overflow-x-auto pt-2 pb-3 [--tile-w:40vw] [--gutter:1rem] sm:[--gutter:1.5rem] sm:[--tile-w:27vw] lg:[--tile-w:20vw] 3xl:[--tile-w:13vw] 4xl:[--tile-w:10.5vw] focus-visible:outline-offset-[-3px]"
          style={{
            paddingInline: `calc(${SHELL_OFFSET} + var(--gutter))`,
            scrollPaddingInline: `calc(${SHELL_OFFSET} + var(--gutter))`,
          }}
        >
          <ol
            className="grid w-max gap-x-4 gap-y-5 sm:gap-x-5 3xl:gap-x-6"
            style={{ gridTemplateColumns: `repeat(${empires.length}, var(--tile-w))` }}
          >
            {empires.map((empire, i) => (
              <FriezeTile key={empire.id} empire={empire} index={i} animate={!reduce} known={known} />
            ))}
            {segments.map(({ band, count }) => (
              <li
                key={band.id}
                aria-hidden
                className={cn("row-start-2 flex h-11 items-center rounded-full px-4 text-[0.95rem] font-semibold", ERA_CLASSES[band.id].fill)}
                style={{ gridColumn: `span ${count}` }}
              >
                <span className="truncate">
                  {band.label}, {band.id === "ancient" ? band.span : band.span.replace(/\s*–\s*/, " to ")}
                </span>
              </li>
            ))}
          </ol>
        </div>
        <div
          className={cn(
            "pointer-events-none absolute inset-y-0 right-0 w-12 bg-gradient-to-l from-indigo to-transparent transition-opacity sm:w-24",
            edges.end && "opacity-0",
          )}
          aria-hidden
        />
      </div>

      <div className="page-shell mt-4 flex justify-end gap-2 px-4 sm:hidden">
        <Button variant="outline-dark" size="icon" className="rounded-full" onClick={() => page(-1)} disabled={edges.start} aria-label="Earlier empires">
          <ChevronLeft className="size-5" aria-hidden />
        </Button>
        <Button variant="outline-dark" size="icon" className="rounded-full" onClick={() => page(1)} disabled={edges.end} aria-label="Later empires">
          <ChevronRight className="size-5" aria-hidden />
        </Button>
      </div>
    </section>
  );
}

function FriezeTile({ empire, index, animate, known }: { empire: LiveEmpire; index: number; animate: boolean; known: boolean }) {
  const band: EraBand | null = eraBand(empire.timePeriod);
  const soon = known && empire.status === "soon";
  const count = empire.liveStoryCount;

  return (
    <motion.li
      className="row-start-1 snap-start"
      // Transform only: framer renders the initial style on the server, and an
      // opacity start would leave the rail blank if hydration never happens.
      // The initial value must match the server render, so reduced motion
      // changes the timing (instant) rather than the starting point.
      initial={{ y: 28 }}
      animate={{ y: 0 }}
      transition={animate ? { duration: 0.9, delay: Math.min(index, 8) * 0.06, ease: [0.22, 1, 0.36, 1] } : { duration: 0 }}
    >
      <Link href={`/empires/${empire.id}/`} className="group block rounded-[var(--radius-card)] focus-visible:outline-offset-4">
        <div className="arch-tall relative aspect-[2/3] overflow-hidden bg-indigo-raised">
          {empire.imageUrl ? (
            <Image
              src={empire.imageUrl}
              alt=""
              fill
              priority={index < 4}
              sizes="(min-width: 2400px) 11vw, (min-width: 1800px) 13vw, (min-width: 1024px) 20vw, (min-width: 640px) 27vw, 40vw"
              className={cn(
                "object-cover transition-transform duration-700 ease-[var(--ease-page)] group-hover:scale-[1.04]",
                soon && "opacity-50 saturate-[0.4]",
              )}
            />
          ) : null}
          <div className="absolute inset-0 bg-gradient-to-t from-indigo-night/85 via-indigo-night/5 to-transparent" />
          <p className="absolute inset-x-3 bottom-3 text-sm font-semibold text-on-dark sm:inset-x-4 sm:bottom-4 sm:text-[0.95rem]">
            {empire.timePeriod}
          </p>
        </div>
        <div className="flex items-start gap-2.5 px-1 pt-3.5">
          {band ? <span className={cn("mt-[0.55em] size-2.5 shrink-0 rounded-full ring-2 ring-white/70", ERA_CLASSES[band].dot)} aria-hidden /> : null}
          <div className="min-w-0">
            <h3 className="font-display text-[1.15rem] font-semibold leading-[1.1] tracking-[-0.01em] text-on-dark decoration-turmeric decoration-[3px] underline-offset-[5px] group-hover:underline sm:text-[1.35rem] 3xl:text-[1.45rem]">
              {empire.name}
            </h3>
            <p className="mt-1 min-h-[1.25rem] text-sm text-on-dark-soft">
              {!known ? null : soon ? "Stories on the way" : `${count} ${count === 1 ? "story" : "stories"}`}
            </p>
          </div>
        </div>
      </Link>
    </motion.li>
  );
}
