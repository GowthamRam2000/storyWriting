"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Pause, Play } from "lucide-react";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { useMediaQuery } from "@/hooks/useMediaQuery";
import { useReducedMotionPref } from "@/hooks/useReducedMotionPref";
import { World3D } from "@/components/world/World3D";
import { TimeLoom } from "@/components/home/TimeLoom";
import { ResumeLink } from "@/components/home/ResumeLink";
import { EmpirePlate } from "@/components/stories/EmpirePlate";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { buttonVariants } from "@/components/ui/button";
import { eraBand, parseEra, type EraBand } from "@/lib/empires";
import { SEATS, emblemInk } from "@/lib/geo";
import { prefetchEmpireDetail } from "@/lib/api";
import { shouldTravel, useTravelStore } from "@/stores/travelStore";
import { FIRST_YEAR, LAST_YEAR, START_YEAR, trackOf, useVoyageStore, yearAt } from "@/stores/voyageStore";
import { cn } from "@/lib/utils";

const OPENING_MS = 6400;
/** The Indus cities stand alone for a moment before time starts to move. */
const FIRST_LOOK_MS = 1300;
/** The shortest time an empire stands in front during the opening. */
const STEP_FORWARD_MS = 620;
const SLOW_MAP_MS = 3500;
const OPENING_KEY = "indian-empires-opening";

function hasSeenOpening(): boolean {
  try {
    return localStorage.getItem(OPENING_KEY) === "seen";
  } catch {
    return false;
  }
}

function rememberOpening() {
  try {
    localStorage.setItem(OPENING_KEY, "seen");
  } catch {
    // Private browsing: it plays again next time.
  }
}

/** Years per second while time runs on its own. */
const PLAY_SPEED = 55;
const TRACK_PER_YEAR = trackOf(LAST_YEAR) - trackOf(LAST_YEAR - 1);
/** How long each ruling empire stands in front while time runs. */
const TURN_MS = 1600;
/** How long the camera falls before the picture opens over it. */
const DIVE_LEAD_MS = 620;

/** Sky and shoreline light by the age of the year you are in. */
const MOOD: Record<EraBand, string> = {
  ancient: "#E8612E",
  classical: "#12B5A2",
  medieval: "#DB4B8C",
  modern: "#4F7BFF",
};
const moodOf = (year: number) => MOOD[eraBand(year < 0 ? `${-year} BCE` : `${year} CE`) ?? "medieval"];

/**
 * Home. The subcontinent at night, and one handle: the year. Moving it lights
 * the capitals that were ruling then; choosing one flies the camera down into
 * it and out onto that empire's own screen.
 */
export function Voyage({ empires }: { empires: LiveEmpire[] }) {
  const { year, selectedId, opened, setYear, select, setOpened } = useVoyageStore();
  const reduceMotion = useReducedMotionPref();
  const wide = useMediaQuery("(min-width: 64rem)");
  const short = useMediaQuery("(max-height: 520px)");
  const router = useRouter();
  const depart = useTravelStore((s) => s.depart);
  const [playing, setPlaying] = useState(false);
  const [diveId, setDiveId] = useState<string | null>(null);
  const markers = useRef(new Map<string, HTMLElement>());
  const diveTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const spans = useMemo(
    () => empires.map((empire) => ({ empire, era: parseEra(empire.timePeriod) })),
    [empires],
  );
  const ruling = useMemo(
    () => spans.filter(({ era }) => era && year >= era.start && year <= era.end).map((s) => s.empire),
    [spans, year],
  );
  const rulingKey = ruling.map((e) => e.id).join();
  const elsewhen = useMemo(
    () =>
      spans
        .flatMap(({ empire, era }) => (era && (year < era.start || year > era.end) ? [{ empire, era }] : []))
        .sort((a, b) => a.era.start - b.era.start),
    [spans, year],
  );
  // Whoever is chosen stays chosen while they still rule; otherwise the
  // best-stocked shelf of the moment steps forward.
  const selected =
    ruling.find((e) => e.id === selectedId) ??
    [...ruling].sort((a, b) => b.liveStoryCount - a.liveStoryCount)[0] ??
    null;

  // While time runs, everyone who rules takes a turn in front: a newcomer at
  // once, then whoever has waited longest.
  const shownAt = useRef(new Map<string, number>());
  useEffect(() => {
    if (!playing || !ruling.length) return;
    const show = (empire: LiveEmpire) => {
      shownAt.current.set(empire.id, performance.now());
      select(empire.id);
    };
    const newcomer = ruling.find((e) => !shownAt.current.has(e.id));
    if (newcomer) show(newcomer);
    const timer = setInterval(() => {
      const waited = (e: LiveEmpire) => shownAt.current.get(e.id) ?? 0;
      show(ruling.reduce((a, b) => (waited(b) < waited(a) ? b : a)));
    }, TURN_MS);
    return () => clearInterval(timer);
  }, [playing, rulingKey]); // eslint-disable-line react-hooks/exhaustive-deps

  // The opening: on a first visit time runs from the Indus cities to START_YEAR
  // while the camera comes down, and each new empire steps forward as it begins.
  const [mapReady, setMapReady] = useState(false);
  const onMapReady = useCallback(() => setMapReady(true), []);
  useEffect(() => {
    if (opened) return;
    if (hasSeenOpening() || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setOpened();
      return;
    }
    setYear(FIRST_YEAR);
    // Touching anything hands time over to the reader.
    const stop = () => {
      rememberOpening();
      setYear(START_YEAR);
      select(null);
      setOpened();
    };
    window.addEventListener("pointerdown", stop, { once: true });
    window.addEventListener("keydown", stop, { once: true });
    window.addEventListener("wheel", stop, { once: true, passive: true });
    // A map that is slow to arrive must not hold up the page.
    const slowMap = setTimeout(onMapReady, SLOW_MAP_MS);
    return () => {
      clearTimeout(slowMap);
      window.removeEventListener("pointerdown", stop);
      window.removeEventListener("keydown", stop);
      window.removeEventListener("wheel", stop);
    };
  }, [opened, setOpened, setYear, select, onMapReady]);

  useEffect(() => {
    if (opened || !mapReady) return;
    let raf = 0;
    let begun = 0;
    let inFront = "";
    let since = 0;
    const step = (now: number) => {
      begun ||= now;
      const t = Math.min(1, Math.max(0, (now - begun - FIRST_LOOK_MS) / OPENING_MS));
      const eased = t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2;
      setYear(yearAt(trackOf(START_YEAR) * eased));
      const { year: at } = useVoyageStore.getState();
      const newest = spans.reduce<(typeof spans)[number] | null>(
        (best, s) => (s.era && at >= s.era.start && at <= s.era.end && (!best?.era || s.era.start > best.era.start) ? s : best),
        null,
      );
      if (newest && newest.empire.id !== inFront && now - since > STEP_FORWARD_MS) {
        inFront = newest.empire.id;
        since = now;
        select(inFront);
      }
      if (t < 1) raf = requestAnimationFrame(step);
      else {
        rememberOpening();
        select(null);
        setOpened();
      }
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
    // `spans` is rebuilt when live counts arrive; restarting time for that would be a jolt.
  }, [opened, mapReady]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!playing) return;
    let raf = 0;
    let last = performance.now();
    let exact = trackOf(useVoyageStore.getState().year);
    const step = (now: number) => {
      exact += ((now - last) / 1000) * PLAY_SPEED * TRACK_PER_YEAR;
      last = now;
      if (exact >= 1) {
        setYear(LAST_YEAR);
        setPlaying(false);
        return;
      }
      setYear(yearAt(exact));
      raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [playing, setYear]);

  useEffect(() => () => {
    if (diveTimer.current) clearTimeout(diveTimer.current);
  }, []);

  const scrub = useCallback(
    (next: number) => {
      setPlaying(false);
      setYear(next);
    },
    [setYear],
  );

  // Its button leaves the lower list as its time arrives, so focus follows it up.
  const chosenChip = useRef<HTMLButtonElement>(null);
  const jumped = useRef(false);
  const jumpTo = (empire: LiveEmpire, era: { start: number; end: number }) => {
    // Far enough inside the reign that a nudge of the timeline does not lose it.
    const inset = Math.min(25, (era.end - era.start) / 4);
    jumped.current = true;
    select(empire.id);
    scrub(Math.min(era.end - inset, Math.max(era.start + inset, year)));
  };
  useEffect(() => {
    if (!jumped.current) return;
    jumped.current = false;
    const chip = chosenChip.current;
    chip?.focus({ preventScroll: true });
    chip?.closest("ul")?.scrollTo({ left: chip.offsetLeft - 16 });
    // The lower row sits under the map on a phone; go back up to see where it led.
    window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
  }, [selected?.id, year, reduceMotion]);

  const enter = (empire: LiveEmpire, event: React.MouseEvent) => {
    if (!shouldTravel(event) || !empire.imageUrl) return;
    event.preventDefault();
    if (diveId) return;
    const href = `/empires/${empire.id}/`;
    const image = empire.imageUrl;
    setPlaying(false);
    setDiveId(empire.id);
    prefetchEmpireDetail(empire.id);
    router.prefetch(href);
    diveTimer.current = setTimeout(() => {
      // The dive brings the capital to the middle of the screen.
      depart({ href, image, origin: { kind: "point", x: window.innerWidth / 2, y: window.innerHeight / 2 } });
    }, DIVE_LEAD_MS);
  };

  // Holds the words' place before anyone rules, so the year does not jump about.
  const told = selected ?? (opened ? null : (empires[0] ?? null));
  // During the opening only the year, the map and the timeline are on stage.
  const curtain = cn(
    "transition-[opacity,translate] duration-700 ease-page",
    !opened && "pointer-events-none translate-y-3 opacity-0 motion-reduce:translate-y-0 motion-reduce:opacity-100",
  );
  const shift = wide ? { x: 0.17, y: -0.14 } : short ? { x: 0.2, y: -0.05 } : { x: 0, y: -0.27 };

  const playButton = reduceMotion ? null : (
    <button
      type="button"
      onClick={() => {
        if (!playing && year >= LAST_YEAR) setYear(FIRST_YEAR);
        shownAt.current.clear();
        setPlaying((v) => !v);
      }}
      aria-label={playing ? "Stop time" : "Let time run"}
      className="grid size-14 shrink-0 place-items-center rounded-full border border-tint/25 bg-indigo-night/70 transition-[color,border-color,scale] duration-200 hover:scale-110 hover:border-turmeric hover:text-gold-ink active:scale-95 lg:mt-1 lg:size-12"
    >
      {playing ? <Pause className="size-5 fill-current" aria-hidden /> : <Play className="size-5 fill-current" aria-hidden />}
    </button>
  );

  const otherTimes = (
    <div className="page-shell mt-4 px-4 pb-10 sm:px-6 lg:mt-4 lg:pb-0 lg:flex lg:items-center lg:gap-4 light:mt-0 light:pt-4">
      <h2 id="elsewhen" className="shrink-0 font-sans text-[1rem] font-semibold text-on-dark lg:pb-1">
        At other times
      </h2>
      <ul
        aria-labelledby="elsewhen"
        className="scrollbar-none -mx-4 mt-2 flex min-w-0 gap-2 overflow-x-auto px-4 py-1 sm:-mx-6 sm:px-6 lg:mx-0 lg:mt-0 lg:flex-1 lg:gap-1.5 lg:px-1 lg:pr-10 lg:[mask-image:linear-gradient(90deg,#000_calc(100%-3rem),transparent)]"
      >
        {elsewhen.map(({ empire, era }) => (
          <li key={empire.id} className="shrink-0">
            <button
              type="button"
              onClick={() => jumpTo(empire, era)}
              aria-label={`${shortName(empire.name)}, ${empire.timePeriod}. Go to that time`}
              style={{ "--dye": emblemInk(empire.color) } as React.CSSProperties}
              className="group inline-flex min-h-11 items-center gap-1.5 rounded-full border border-tint/20 bg-indigo-night/60 py-1 pl-2.5 pr-3 text-[1rem] font-medium text-on-dark transition-[background-color,border-color,translate,scale] duration-200 ease-page hover:border-[var(--dye)] hover:bg-indigo-raised active:scale-95 motion-safe:hover:-translate-y-0.5 light:bg-paper/60"
            >
              <EmpireEmblem id={empire.id} className="size-5 text-[var(--dye)] transition-transform duration-300 ease-bounce group-hover:scale-125" />
              {shortName(empire.name)}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );

  return (
    <>
      <section
        aria-labelledby="voyage-title"
        className="on-dark relative -mt-16 flex min-h-[calc(100svh-2.75rem)] flex-col max-lg:portrait:min-h-[max(calc(100svh-2.75rem),42rem)] lg:min-h-svh overflow-hidden bg-indigo-night text-on-dark"
      >
        <World3D
          fires={empires.map((e) => ({ id: e.id, color: e.color, power: ruling.includes(e) ? 1 : 0 }))}
          mood={moodOf(year)}
          spin={trackOf(year) * 4.1}
          focusId={selected?.id}
          diveId={diveId}
          markers={markers}
          shift={shift}
          approach={opened ? 1 : trackOf(year) / trackOf(START_YEAR)}
          onReady={onMapReady}
        />

        {/* Quiet ground under the words; the map keeps the rest of the screen. */}
        <div
          className={cn(
            "pointer-events-none absolute inset-0 transition-opacity duration-500 light:hidden",
            "bg-[linear-gradient(90deg,rgb(var(--shade)/0.86)_0%,rgb(var(--shade)/0.62)_26%,transparent_52%),linear-gradient(0deg,rgb(var(--shade)/0.94)_0%,rgb(var(--shade)/0.7)_18%,transparent_40%)]",
            "max-lg:bg-[linear-gradient(0deg,rgb(var(--shade)/0.97)_0%,rgb(var(--shade)/0.9)_44%,transparent_64%)]",
            diveId && "opacity-0",
          )}
          aria-hidden
        />

        {/* Capitals on the map */}
        <div className={cn("absolute inset-0 transition-opacity duration-300", diveId && "opacity-0")}>
          {empires.map((empire) => {
            const seat = SEATS[empire.id];
            if (!seat) return null;
            const lit = ruling.includes(empire);
            const chosen = empire.id === selected?.id;
            return (
              <button
                key={empire.id}
                type="button"
                ref={(el) => {
                  if (el) markers.current.set(empire.id, el);
                  else markers.current.delete(empire.id);
                }}
                // The list beside the map offers the same choices in reading order.
                tabIndex={-1}
                aria-hidden
                onClick={(e) => {
                  setPlaying(false);
                  if (chosen) enter(empire, e);
                  else select(empire.id);
                }}
                className={cn(
                  "group invisible absolute left-0 top-0 size-0 transition-opacity duration-500",
                  lit ? "opacity-100" : "pointer-events-none opacity-0",
                  chosen && "z-10",
                )}
              >
                {chosen ? (
                  <span
                    className="absolute grid size-11 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full border-2 border-current bg-indigo-night/90 light:bg-paper"
                    style={{ color: emblemInk(empire.color) }}
                  >
                    <EmpireEmblem id={empire.id} className="size-7" />
                  </span>
                ) : (
                  <span
                    className="absolute block h-[3rem] w-9 -translate-x-1/2 -translate-y-1/2 overflow-hidden rounded-b-[0.3rem] rounded-t-full transition-[scale,box-shadow] duration-300 ease-bounce group-hover:scale-125 lg:h-[3.5rem] lg:w-[2.6rem]"
                    style={{ boxShadow: `0 0 0 2px ${emblemInk(empire.color)}, 0 8px 16px -6px rgb(7 10 31 / 0.6)` }}
                  >
                    <EmpirePlate empireId={empire.id} />
                  </span>
                )}
                <span
                  className={cn(
                    "absolute whitespace-nowrap font-display text-[1rem] font-semibold transition-[translate,color] duration-300 ease-page group-hover:text-gold-ink [text-shadow:0_1px_3px_var(--color-indigo-night),0_0_14px_var(--color-indigo-night)] light:rounded-full light:bg-paper light:px-2 light:py-0.5 light:text-[0.95rem] light:leading-tight light:[text-shadow:none]",
                    seat.side === "below" ? "left-0 top-9 -translate-x-1/2" : "top-0 -translate-y-1/2",
                    seat.side === "right" && "left-7 group-hover:translate-x-1.5",
                    seat.side === "left" && "right-7 group-hover:-translate-x-1.5",
                    // Smaller screens name the chosen capital on its button instead.
                    "max-lg:hidden",
                    // The chosen capital is named under its drawing.
                    chosen && "hidden",
                  )}
                >
                  {seat.place}
                </span>
                {chosen && lit ? (
                  <span
                    className={cn(
                      "absolute flex w-[4.75rem] flex-col items-center gap-1.5 lg:w-[8.25rem] 3xl:w-[11rem] [@media(max-height:520px)]:hidden",
                      // Out towards the nearer edge of the map, clear of the other capitals.
                      // The far west turns inward: its edge is the screen's, or the words'.
                      seat.lon > 90 || (seat.lon < 77 && seat.lon > 72) ? "right-8 origin-right lg:right-12" : "left-8 origin-left lg:left-12",
                      seat.lat > 23 ? "-top-10 lg:-top-14" : "bottom-[-2.25rem] lg:bottom-[-4rem]",
                      "motion-safe:animate-[plate-rise_600ms_var(--ease-bounce)_both]",
                    )}
                  >
                    <span
                      className="relative block aspect-[3/4] w-full overflow-hidden rounded-b-[0.5rem] rounded-t-[999px] transition-[scale] duration-300 ease-bounce group-hover:scale-[1.06]"
                      style={{ boxShadow: `0 0 0 3px ${emblemInk(empire.color)}, 0 18px 36px -12px rgb(7 10 31 / 0.6)` }}
                    >
                      <EmpirePlate empireId={empire.id} />
                    </span>
                    <span className="whitespace-nowrap font-display text-[1rem] font-semibold [text-shadow:0_1px_3px_var(--color-indigo-night),0_0_14px_var(--color-indigo-night)] light:rounded-full light:bg-paper light:px-2 light:py-0.5 light:text-[0.95rem] light:leading-tight light:[text-shadow:none] max-lg:hidden">
                      {seat.place}
                    </span>
                  </span>
                ) : null}
              </button>
            );
          })}
        </div>

        {/* The question and its answer */}
        <div
          className={cn(
            "page-shell pointer-events-none relative z-20 flex flex-1 flex-col justify-end px-4 pt-20 lg:short:pt-16 transition-opacity duration-300 sm:px-6 lg:justify-center",
            diveId && "opacity-0",
          )}
        >
          <div className="pointer-events-auto max-w-[34rem] 3xl:max-w-[44rem] light:max-lg:-mx-4 light:max-lg:max-w-none light:max-lg:rounded-t-[1.5rem] light:max-lg:border-t light:max-lg:border-line light:max-lg:bg-limewash light:max-lg:px-4 light:max-lg:pt-5 light:sm:max-lg:-mx-6 light:sm:max-lg:px-6">
            <h1 id="voyage-title" className="font-display">
              <span className="block text-[clamp(1.15rem,1rem+0.6vw,1.75rem)] font-semibold leading-tight">Who ruled in</span>
              <span className="font-title mt-1 flex items-baseline gap-[0.12em] text-[min(clamp(4.5rem,2rem+9vw,13rem),21svh)] lg:short:text-[16svh] leading-[0.86] tabular-nums tracking-[-0.02em]">
                {Math.abs(year)}
                <span className="text-[0.3em] tracking-normal text-gold-ink">{year < 0 ? "BCE" : "CE"}?</span>
              </span>
            </h1>
            <p className={cn("mt-1 text-[1rem] font-medium leading-snug text-gold-ink sm:text-[1.125rem] lg:mt-3 lg:short:mt-1 [@media(max-height:520px)]:hidden", curtain)}>
              Stories from India&apos;s past. Pick a year to begin.
            </p>

            <ul className={cn("scrollbar-none -mx-4 mt-4 flex gap-2 overflow-x-auto px-4 sm:-mx-6 sm:px-6 lg:mx-0 lg:mt-6 lg:short:mt-3 lg:flex-wrap lg:overflow-visible lg:px-0", curtain, !opened && "h-11 lg:h-24 lg:overflow-hidden")} aria-label="Empires ruling in this year">
              {ruling.map((empire) => {
                const chosen = empire.id === selected?.id;
                return (
                  <li key={empire.id} className="shrink-0">
                    <button
                      ref={chosen ? chosenChip : undefined}
                      type="button"
                      aria-pressed={chosen}
                      onClick={() => {
                        setPlaying(false);
                        select(empire.id);
                      }}
                      style={{ "--dye": emblemInk(empire.color) } as React.CSSProperties}
                      className={cn(
                        "group inline-flex min-h-11 items-center gap-2 rounded-full border py-1 pl-2 pr-3.5 text-[0.95rem] font-semibold transition-[color,background-color,border-color,translate,scale] duration-200 ease-page active:scale-95 motion-safe:hover:-translate-y-0.5",
                        chosen
                          ? "border-transparent bg-on-dark text-indigo-night"
                          : "border-tint/20 bg-indigo-night/60 text-on-dark hover:border-[var(--dye)] hover:bg-indigo-raised light:bg-paper",
                      )}
                    >
                      <span
                        className={cn("grid size-7 place-items-center rounded-full", chosen && "bg-indigo-night")}
                        style={{ color: emblemInk(empire.color) }}
                      >
                        <EmpireEmblem id={empire.id} className="size-5 transition-transform duration-300 ease-bounce group-hover:-rotate-12 group-hover:scale-125" />
                      </span>
                      {shortName(empire.name)}
                    </button>
                  </li>
                );
              })}
            </ul>

            {ruling.length || !opened ? null : (
              <p className="mt-4 max-w-[46ch] text-[1rem] leading-relaxed text-on-dark sm:text-[1.1875rem] lg:mt-6">
                The Indus cities have emptied and the next kingdoms are not yet named. No empire in this library ruled in this year.
              </p>
            )}

            {told ? (
              <div className={cn("mt-4 lg:mt-6 lg:short:mt-3", curtain)}>
                <p className="line-clamp-3 min-h-[2lh] max-w-[46ch] text-[1rem] leading-relaxed text-on-dark max-lg:portrait:[@media(max-height:700px)]:hidden sm:text-[1.1875rem] 3xl:text-[1.35rem] [@media(max-height:520px)]:hidden">
                  {told.description}
                </p>
                <div className="mt-4 flex flex-wrap items-center gap-3 lg:mt-6 lg:short:mt-3">
                  <Link
                    href={`/empires/${told.id}/`}
                    onClick={(e) => enter(told, e)}
                    className={buttonVariants({ variant: "primary", size: "lg" })}
                  >
                    Fly to {SEATS[told.id]?.place ?? shortName(told.name)}
                  </Link>
                  {/* On a phone the timeline needs the whole width, so the button moves up here. */}
                  {wide ? null : playButton}
                  <ResumeLink />
                </div>
              </div>
            ) : null}
          </div>
        </div>

        <div
          className={cn(
            // A hair short of solid. Behind a fully solid panel Chrome skips the map's
            // hidden strip, but counts it from the wrong end and cuts off the north.
            "relative z-20 transition-opacity duration-300 light:border-line light:bg-limewash/99 light:lg:mt-5 light:lg:border-t",
            diveId && "opacity-0",
          )}
        >
        {wide ? <div className={curtain}>{otherTimes}</div> : null}
        <div className="page-shell mt-5 flex items-start gap-3 px-4 pb-4 sm:gap-5 sm:px-6 lg:mt-4 lg:pb-5">
          {wide ? playButton : null}
          <div className="min-w-0 flex-1">
            <TimeLoom empires={empires} year={year} selectedId={selected?.id ?? null} onYear={scrub} />
          </div>
        </div>
        </div>
      </section>
      {/* A phone needs its whole screen for the map, so these wait just under it. */}
      {wide ? null : <div className="on-dark bg-indigo-night text-on-dark"><div className={curtain}>{otherTimes}</div></div>}
    </>
  );
}

/** "Rajput Kingdoms (Mewar)" → "Mewar"; "Chola Empire" → "Chola". */
function shortName(name: string): string {
  const inner = name.match(/\((.+)\)/)?.[1];
  return inner ?? name.replace(/\s+(Empire|Dynasty|Kingdom|Kingdoms)$/i, "");
}
