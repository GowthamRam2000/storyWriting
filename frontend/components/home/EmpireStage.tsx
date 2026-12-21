"use client";

import { useCallback, useEffect, useMemo, useRef, useState, useSyncExternalStore } from "react";
import Image from "next/image";
import Link from "next/link";
import { ChevronLeft, ChevronRight, Pause, Play } from "lucide-react";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { ERA_BANDS, ERA_CLASSES, eraBand } from "@/lib/empires";
import { buttonVariants } from "@/components/ui/button";
import { KeyArtCanvas } from "@/components/fx/KeyArtCanvas";
import { cn } from "@/lib/utils";

const DWELL_MS = 9000;
/** Long enough that sweeping the pointer across the rail doesn't strobe the backdrop. */
const HOVER_INTENT_MS = 140;

/**
 * The home title screen. One empire holds the stage at a time: its painting
 * fills the viewport, its name is the title, and the rail along the bottom
 * selects the next one (pointer, touch, or arrow keys). Selecting previews;
 * the button or a second press on the selected tile enters.
 */
export function EmpireStage({ empires }: { empires: LiveEmpire[] }) {
  const reduceMotion = usePrefersReducedMotion();
  const [index, setIndex] = useState(0);
  const [held, setHeld] = useState(false);
  const [userPaused, setUserPaused] = useState(false);
  // Backdrops mount once visited (plus neighbours) so a crossfade never waits
  // on the network, without fetching all 18 paintings up front.
  const [mounted, setMounted] = useState<Set<number>>(() => new Set([0, 1]));
  // True once the WebGL layer has drawn; the image stack then steps back.
  const [glReady, setGlReady] = useState(false);
  const onGlReady = useCallback(() => setGlReady(true), []);
  const artUrls = useMemo(() => empires.map((e) => e.imageUrl ?? ""), [empires]);
  const railRef = useRef<HTMLDivElement>(null);
  const hoverTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const total = empires.length;
  const safeIndex = total ? Math.min(index, total - 1) : 0;
  const active = empires[safeIndex];
  const autoplay = !reduceMotion && !held && !userPaused && total > 1;

  const select = useCallback(
    (next: number) => {
      if (!total) return;
      const wrapped = ((next % total) + total) % total;
      setIndex(wrapped);
      setMounted((prev) => {
        const add = [wrapped, (wrapped + 1) % total, (wrapped - 1 + total) % total].filter((i) => !prev.has(i));
        return add.length ? new Set([...prev, ...add]) : prev;
      });
    },
    [total],
  );

  useEffect(() => {
    if (!autoplay) return;
    const timer = setTimeout(() => select(safeIndex + 1), DWELL_MS);
    return () => clearTimeout(timer);
  }, [autoplay, safeIndex, select]);

  // Scroll the rail itself, never the page: scrollIntoView would drag the
  // whole document down to the rail on every auto-advance.
  useEffect(() => {
    const rail = railRef.current;
    const tile = rail?.children[safeIndex] as HTMLElement | undefined;
    if (!rail || !tile) return;
    rail.scrollTo({
      left: tile.offsetLeft - (rail.clientWidth - tile.clientWidth) / 2,
      behavior: reduceMotion ? "auto" : "smooth",
    });
  }, [safeIndex, reduceMotion]);

  useEffect(() => () => {
    if (hoverTimer.current) clearTimeout(hoverTimer.current);
  }, []);

  if (!active) return <div className="-mt-16 min-h-svh bg-indigo-night" aria-hidden />;

  const band = eraBand(active.timePeriod);
  const era = band ? ERA_BANDS.find((b) => b.id === band) : null;
  const live = active.status === "live";

  function onRailKey(event: React.KeyboardEvent) {
    const step = event.key === "ArrowRight" ? 1 : event.key === "ArrowLeft" ? -1 : 0;
    if (!step) return;
    event.preventDefault();
    const next = (((safeIndex + step) % total) + total) % total;
    select(next);
    (railRef.current?.children[next] as HTMLElement | undefined)?.focus({ preventScroll: true });
  }

  return (
    <section
      aria-label="Choose an empire"
      className="on-dark film-grain relative -mt-16 flex min-h-svh flex-col justify-end overflow-hidden bg-indigo-night text-on-dark"
      onPointerEnter={(e) => e.pointerType === "mouse" && setHeld(true)}
      onPointerLeave={() => setHeld(false)}
      onFocus={() => setHeld(true)}
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget as Node | null)) setHeld(false);
      }}
    >
      {/* Key art. Stacked and cross-faded with CSS so it works without JS animation. */}
      <div className="absolute inset-0" aria-hidden>
        {empires.map((empire, i) =>
          mounted.has(i) && empire.imageUrl ? (
            <div
              key={empire.id}
              className={cn(
                "absolute inset-0 transition-opacity duration-[1400ms] ease-out",
                i === safeIndex ? "opacity-100" : "opacity-0",
              )}
            >
              <Image
                src={empire.imageUrl}
                alt=""
                fill
                priority={i === 0}
                sizes="100vw"
                className={cn(
                  "object-cover object-[center_35%]",
                  i === safeIndex && !reduceMotion && !glReady && "animate-[ken-burns_22s_ease-out_forwards]",
                )}
              />
            </div>
          ) : null,
        )}
        {artUrls.every(Boolean) ? (
          <KeyArtCanvas images={artUrls} index={safeIndex} tint={active.color} onReady={onGlReady} />
        ) : null}
        {/* Scrims: a reading side on the left, a floor for the rail, a soft vignette. */}
        <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(6,6,8,0.92)_0%,rgba(6,6,8,0.62)_34%,rgba(6,6,8,0.08)_68%,rgba(6,6,8,0.28)_100%)] max-md:bg-[linear-gradient(180deg,rgba(6,6,8,0.4)_0%,rgba(6,6,8,0.05)_12%,rgba(6,6,8,0.72)_26%,rgba(6,6,8,0.9)_50%,rgba(6,6,8,0.97)_100%)]" />
        <div className="absolute inset-x-0 bottom-0 h-[46%] bg-[linear-gradient(180deg,transparent,rgba(6,6,8,0.86)_62%,#060608)]" />
        <div className="absolute inset-0 bg-[radial-gradient(120%_90%_at_60%_40%,transparent_55%,rgba(0,0,0,0.55))]" />
        {/* The empire's own colour, as light spilling up from the floor. */}
        <div
          className="absolute -bottom-[30%] -left-[10%] size-[70%] rounded-full opacity-40 blur-[120px] transition-colors duration-[1400ms]"
          style={{ backgroundColor: active.color || "#F2B441" }}
        />
      </div>

      <div className="page-shell relative z-10 px-4 pt-[clamp(5.5rem,13svh,8.5rem)] sm:px-6">
        <h1 className="hud-label max-w-[40ch] text-on-dark-soft">Two thousand years of India, told as stories</h1>

        <div key={active.id} className="mt-[clamp(0.75rem,2.5svh,1.75rem)] max-w-[62rem] motion-safe:animate-[title-rise_700ms_var(--ease-page)_both]">
          <div className="hud-label flex flex-wrap items-center gap-x-4 gap-y-2 text-turmeric">
            <span className="tabular-nums">
              {String(safeIndex + 1).padStart(2, "0")}
              <span className="text-on-dark-soft"> / {String(total).padStart(2, "0")}</span>
            </span>
            {era && band ? (
              <span className="flex items-center gap-2 text-on-dark">
                <span className={cn("size-2 rounded-full", ERA_CLASSES[band].dot)} aria-hidden />
                {era.label}
              </span>
            ) : null}
            {active.timePeriod ? <span className="text-on-dark-soft">{active.timePeriod}</span> : null}
          </div>

          <p className="text-title mt-4 text-balance text-on-dark [font-size:min(clamp(2.75rem,1.2rem+6.4vw,9rem),15svh)]" aria-live={autoplay ? "off" : "polite"}>
            {active.name}
          </p>

          {active.description ? (
            <p className="mt-5 max-w-[52ch] text-[1.125rem] leading-relaxed text-on-dark/90 max-sm:line-clamp-2 sm:text-[1.25rem] 3xl:text-[1.4rem] [@media(max-height:520px)]:hidden">
              {active.description}
            </p>
          ) : null}
          <p className="mt-3 text-[0.95rem] text-on-dark-soft">
            {active.region}
            {live ? `, ${active.liveStoryCount} illustrated stories` : ", stories on the way"}
          </p>

          <div className="mt-7 flex flex-col gap-3 min-[420px]:flex-row min-[420px]:flex-wrap">
            <Link href={`/empires/${active.id}/`} className={buttonVariants({ variant: "primary", size: "lg" })}>
              <Play className="size-5 fill-current" aria-hidden />
              {live ? `Enter the ${shortName(active.name)}` : `See the ${shortName(active.name)}`}
            </Link>
            <Link
              href="/empires/"
              className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "bg-indigo-night/45 backdrop-blur-sm max-sm:hidden")}
            >
              All empires
            </Link>
          </div>
        </div>
      </div>

      {/* The rail. Chronological, so moving right moves forward in time. */}
      <div className="relative z-10 mt-[clamp(1.25rem,4svh,3.5rem)] pb-5 md:pb-7">
        <div className="page-shell flex items-center justify-between gap-4 px-4 sm:px-6">
          <p className="hud-label text-on-dark-soft">Every empire, in order of founding</p>
          <div className="flex items-center gap-2">
            {!reduceMotion ? (
              <button
                type="button"
                onClick={() => setUserPaused((p) => !p)}
                aria-pressed={userPaused}
                aria-label={userPaused ? "Resume the slideshow" : "Pause the slideshow"}
                className="grid size-11 place-items-center rounded-full border border-white/20 bg-indigo-night/45 text-on-dark backdrop-blur-sm transition hover:border-white/45 hover:bg-white/10"
              >
                {userPaused ? <Play className="size-4 fill-current" /> : <Pause className="size-4 fill-current" />}
              </button>
            ) : null}
            <button
              type="button"
              onClick={() => select(safeIndex - 1)}
              aria-label="Previous empire"
              className="grid size-11 place-items-center rounded-full border border-white/20 bg-indigo-night/45 text-on-dark backdrop-blur-sm transition hover:border-white/45 hover:bg-white/10"
            >
              <ChevronLeft className="size-5" />
            </button>
            <button
              type="button"
              onClick={() => select(safeIndex + 1)}
              aria-label="Next empire"
              className="grid size-11 place-items-center rounded-full border border-white/20 bg-indigo-night/45 text-on-dark backdrop-blur-sm transition hover:border-white/45 hover:bg-white/10"
            >
              <ChevronRight className="size-5" />
            </button>
          </div>
        </div>

        <div
          ref={railRef}
          onKeyDown={onRailKey}
          className="scrollbar-none mt-4 flex snap-x gap-3 overflow-x-auto scroll-px-4 px-4 pb-3 pt-3 sm:scroll-px-6 sm:gap-4 sm:px-[max(1.5rem,calc((100vw-min(92vw,160rem))/2+1.5rem))]"
        >
          {empires.map((empire, i) => {
            const selected = i === safeIndex;
            return (
              <Link
                key={empire.id}
                href={`/empires/${empire.id}/`}
                aria-current={selected ? "true" : undefined}
                tabIndex={selected ? 0 : -1}
                onClick={(e) => {
                  // First press selects, second enters: touch has no hover to preview with.
                  if (!selected) {
                    e.preventDefault();
                    select(i);
                  }
                }}
                onFocus={() => select(i)}
                onPointerEnter={(e) => {
                  if (e.pointerType !== "mouse") return;
                  if (hoverTimer.current) clearTimeout(hoverTimer.current);
                  hoverTimer.current = setTimeout(() => select(i), HOVER_INTENT_MS);
                }}
                onPointerLeave={() => {
                  if (hoverTimer.current) clearTimeout(hoverTimer.current);
                }}
                className={cn(
                  "group relative w-[9.5rem] shrink-0 snap-start rounded-[0.875rem] outline-none transition-[transform,opacity] duration-300 ease-page sm:w-[12rem] xl:w-[14rem] 3xl:w-[17rem]",
                  selected ? "z-10 -translate-y-1.5 opacity-100" : "opacity-55 hover:opacity-90 focus-visible:opacity-100",
                )}
              >
                <span
                  className={cn(
                    "relative block aspect-[16/10] overflow-hidden rounded-[0.875rem] bg-indigo-raised transition-shadow duration-300",
                    selected ? "shadow-select" : "ring-1 ring-white/10",
                  )}
                >
                  {empire.imageUrl ? (
                    <Image
                      src={empire.imageUrl}
                      alt=""
                      fill
                      sizes="(min-width: 1800px) 272px, (min-width: 1280px) 224px, (min-width: 640px) 192px, 152px"
                      className="object-cover"
                    />
                  ) : null}
                  <span className="absolute inset-0 bg-[linear-gradient(180deg,transparent_45%,rgba(6,6,8,0.8))]" />
                  {selected && autoplay ? (
                    <span
                      key={`${empire.id}-progress`}
                      className="absolute inset-x-0 bottom-0 h-1 origin-left bg-turmeric animate-[rail-progress_linear_forwards]"
                      style={{ animationDuration: `${DWELL_MS}ms` }}
                    />
                  ) : null}
                </span>
                <span className="mt-2.5 block truncate font-display text-[1.0625rem] font-semibold leading-tight text-on-dark">
                  {empire.name}
                </span>
                <span className="block truncate text-sm text-on-dark-soft">{empire.timePeriod}</span>
              </Link>
            );
          })}
        </div>
      </div>
    </section>
  );
}

const REDUCED_QUERY = "(prefers-reduced-motion: reduce)";
function subscribeReduced(onChange: () => void) {
  const mq = window.matchMedia(REDUCED_QUERY);
  mq.addEventListener("change", onChange);
  return () => mq.removeEventListener("change", onChange);
}
/**
 * Reads the preference with a server snapshot of false, so hydration matches
 * the server markup and the real value lands in a follow-up render. Reading it
 * during the first render made the tree re-mount and dropped child fetches.
 */
function usePrefersReducedMotion(): boolean {
  return useSyncExternalStore(
    subscribeReduced,
    () => window.matchMedia(REDUCED_QUERY).matches,
    () => false,
  );
}

/** "Gupta Empire" → "Gupta Empire"; long names lose the parenthetical so the button stays one line. */
function shortName(name: string): string {
  return name.replace(/\s*\(.*\)\s*/, "").trim();
}
