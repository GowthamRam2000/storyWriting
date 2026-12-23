"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { GalleryVertical, Pause, Play } from "lucide-react";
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
import { FIRST_YEAR, START_YEAR, hasSeenOpening, rememberOpening, trackOf, useVoyageStore, yearAt } from "@/stores/voyageStore";
import { cn } from "@/lib/utils";

/** The bar across the top of every page. */
const HEADER_PX = 64;
const OPENING_MS = 10000;
/** The first kingdom stands alone for a moment before time starts to move. */
const FIRST_LOOK_MS = 1300;
/** The shortest time an empire stands in front during the opening. */
const STEP_FORWARD_MS = 950;
const SLOW_MAP_MS = 3500;
/** The tour gives every empire the same two seconds, the way there included. */
const STOP_MS = 2000;
/** How long it takes to reach the next stop, `far` along the timeline. */
const glideFor = (far: number) => (far > 0 ? Math.min(900, Math.max(600, far * 8000)) : 300);
/** The flight down to a capital: the first of a visit takes in the view, and a phone's is always short. */
const FLIGHT_S = { first: 4.2, again: 2.8, phone: 2.6 };
/** If the flight does not arrive, the picture opens over the map instead. */
const PATIENCE_MS = 1600;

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
export function Voyage({
  empires,
  waiting = false,
  onTimeline,
}: {
  empires: LiveEmpire[];
  /** The screen is not known yet: fetch no 3D and start no clock, in case this is a phone. */
  waiting?: boolean;
  /** On a phone: back to the paintings. */
  onTimeline?: () => void;
}) {
  const { year, selectedId, opened, hasFlown, setYear, select, setOpened, setFlown } = useVoyageStore();
  const reduceMotion = useReducedMotionPref();
  const wide = useMediaQuery("(min-width: 64rem)");
  const short = useMediaQuery("(max-height: 520px)");
  const router = useRouter();
  const depart = useTravelStore((s) => s.depart);
  const [playing, setPlaying] = useState(false);
  const [dive, setDive] = useState<{ id: string; image: string; seconds: number; href: string; place: string } | null>(null);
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
  const elsewhen = useMemo(
    () =>
      spans
        .flatMap(({ empire, era }) => (era && (year < era.start || year > era.end) ? [{ empire, era }] : []))
        .sort((a, b) => a.era.start - b.era.start),
    [spans, year],
  );
  // Whoever is chosen stays chosen while they still rule; otherwise the
  // best-stocked shelf of the moment steps forward. The tour picks for itself.
  const selected =
    ruling.find((e) => e.id === selectedId) ??
    (playing ? null : [...ruling].sort((a, b) => b.liveStoryCount - a.liveStoryCount)[0]) ??
    null;

  // The opening: on a first visit time runs from the first kingdom to START_YEAR
  // while the camera comes down, and each new empire steps forward as it begins.
  const [mapReady, setMapReady] = useState(false);
  const onMapReady = useCallback(() => setMapReady(true), []);
  useEffect(() => {
    if (waiting || opened) return;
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
  }, [waiting, opened, setOpened, setYear, select, onMapReady]);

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

  // The tour: glide to where each empire begins, rest there long enough to read
  // about it, and go on to the next, from the first kingdom to the last.
  const [restMs, setRestMs] = useState(0);
  const reached = useRef(-1);
  /** It ran to the end, so the next one begins again. */
  const toured = useRef(false);
  useEffect(() => {
    if (!playing) return;
    const stops = spans
      .flatMap(({ empire, era }) => (era ? [{ id: empire.id, year: era.start }] : []))
      .sort((a, b) => a.year - b.year);
    const { year: now } = useVoyageStore.getState();
    // Paused at a stop, it takes that one up again; moved elsewhere, it goes on from there.
    let at = stops[reached.current]?.year === now ? reached.current : stops.findIndex((s) => s.year >= now);
    if (now === START_YEAR || at < 0 || (toured.current && now === stops.at(-1)?.year)) at = 0;
    toured.current = false;
    let raf = 0;
    let rest: ReturnType<typeof setTimeout> | undefined;
    const visit = () => {
      const stop = stops[at];
      if (!stop) {
        toured.current = true;
        setPlaying(false);
        return;
      }
      const from = trackOf(useVoyageStore.getState().year);
      const far = trackOf(stop.year) - from;
      const glide = glideFor(Math.abs(far));
      const arrive = () => {
        reached.current = at;
        setYear(stop.year);
        const ms = STOP_MS - glide;
        setRestMs(ms);
        rest = setTimeout(() => {
          setRestMs(0);
          at++;
          visit();
        }, ms);
      };
      select(stop.id);
      let begun = 0;
      const step = (time: number) => {
        begun ||= time;
        const x = Math.min(1, (time - begun) / glide);
        if (x >= 1) return arrive();
        if (far) setYear(yearAt(from + far * (x * x * (3 - 2 * x))));
        raf = requestAnimationFrame(step);
      };
      raf = requestAnimationFrame(step);
    };
    visit();
    return () => {
      cancelAnimationFrame(raf);
      clearTimeout(rest);
      setRestMs(0);
    };
    // `spans` is rebuilt when live counts arrive, which must not start a stop again.
  }, [playing, setYear, select]); // eslint-disable-line react-hooks/exhaustive-deps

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

  // The tour's empire is often the newest, so the last in a row that runs off the side.
  useEffect(() => {
    const chip = playing ? chosenChip.current : null;
    chip?.closest("ul")?.scrollTo({ left: chip.offsetLeft - 16, behavior: "smooth" });
  }, [playing, selected?.id]);

  const enter = (empire: LiveEmpire, event: React.MouseEvent) => {
    if (!shouldTravel(event) || !empire.imageUrl) return;
    event.preventDefault();
    if (dive) return;
    const href = `/empires/${empire.id}/`;
    const image = empire.imageUrl;
    setPlaying(false);
    const seconds = wide ? (hasFlown ? FLIGHT_S.again : FLIGHT_S.first) : FLIGHT_S.phone;
    setFlown();
    setDive({ id: empire.id, image, seconds, href, place: SEATS[empire.id]?.place ?? shortName(empire.name) });
    prefetchEmpireDetail(empire.id);
    router.prefetch(href);
    diveTimer.current = setTimeout(() => land(false, { href, image }), seconds * 1000 + PATIENCE_MS);
  };
  /** Inside the gate the picture fills the window already; from anywhere else it opens from the middle. */
  const land = (inside: boolean, to: { href: string; image: string } | null = dive) => {
    if (!to) return;
    if (diveTimer.current) clearTimeout(diveTimer.current);
    depart({
      href: to.href,
      image: to.image,
      origin: inside ? { kind: "window" } : { kind: "point", x: window.innerWidth / 2, y: window.innerHeight / 2 },
    });
  };

  // Holds the words' place before anyone rules, so the year does not jump about.
  const told =
    selected ??
    (playing && ruling.length ? (empires.find((e) => e.id === selectedId) ?? null) : opened ? null : (empires[0] ?? null));
  // During the opening only the year, the map and the timeline are on stage.
  const curtain = cn(
    "transition-[opacity,translate] duration-700 ease-page",
    !opened && "pointer-events-none translate-y-3 opacity-0 motion-reduce:translate-y-0 motion-reduce:opacity-100",
  );
  const shift = wide ? { x: playing ? 0.2 : 0.17, y: -0.14 } : short ? { x: 0.2, y: -0.05 } : { x: 0, y: -0.27 };

  // The map gets whatever the words (upright) or the timeline (wide) leave free, measured
  // rather than guessed: phones with the same width differ by 200px in height.
  const words = useRef<HTMLDivElement>(null);
  const timeline = useRef<HTMLDivElement>(null);
  const [band, setBand] = useState<{ top: number; bottom: number } | null>(null);
  useEffect(() => {
    const el = wide ? timeline.current : words.current;
    const section = el?.closest("section");
    if (short || !el || !section) return;
    const measure = () => {
      const bottom = Math.round(el.getBoundingClientRect().top - section.getBoundingClientRect().top);
      setBand((was) => (was?.bottom === bottom ? was : { top: HEADER_PX, bottom }));
    };
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    ro.observe(section);
    return () => ro.disconnect();
  }, [wide, short]);

  const playButton = reduceMotion ? null : (
    <button
      type="button"
      onClick={() => setPlaying((v) => !v)}
      className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "relative overflow-hidden px-5 max-[24rem]:px-4 max-lg:bg-indigo-night/60")}
    >
      {playing ? <Pause className="size-5 fill-current" aria-hidden /> : <Play className="size-5 fill-current" aria-hidden />}
      {playing ? "Pause" : "Play the tour"}
      {/* Fills while the tour rests, so a still year does not look stuck. */}
      {restMs ? (
        <span
          className="absolute inset-x-0 bottom-0 h-1 origin-left bg-turmeric"
          style={{ animation: `rail-progress ${restMs}ms linear both` }}
          aria-hidden
        />
      ) : null}
    </button>
  );

  // Beside the year it sets running, where a thumb and an eye both find it.
  const phonePlay = reduceMotion ? null : (
    <button
      type="button"
      onClick={() => setPlaying((v) => !v)}
      aria-label={playing ? "Pause the tour" : "Play the tour"}
      className={cn("absolute bottom-0 right-0 flex h-14 items-center gap-2 overflow-hidden rounded-full border border-tint/25 bg-indigo-night/60 pl-4 pr-5 font-sans text-[1rem] font-semibold tracking-normal text-on-dark transition active:scale-95 light:bg-paper", curtain)}
    >
      {playing ? <Pause className="size-5 fill-current" aria-hidden /> : <Play className="size-5 fill-current" aria-hidden />}
      {playing ? "Pause" : "Play"}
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
        className="on-dark relative -mt-16 phone:mt-0 flex min-h-[calc(100svh-2.75rem)] flex-col max-lg:portrait:min-h-[max(calc(100svh-2.75rem),42rem)] phone:min-h-[max(calc(100svh-var(--dock)),38rem)] lg:min-h-svh overflow-hidden bg-indigo-night text-on-dark"
      >
        {waiting ? null : <World3D
          fires={empires.map((e) => ({ id: e.id, color: e.color, power: ruling.includes(e) ? 1 : 0 }))}
          mood={moodOf(year)}
          spin={trackOf(year) * 4.1}
          focusId={playing ? selectedId : selected?.id}
          dive={dive}
          onLanded={land}
          markers={markers}
          shift={shift}
          close={playing}
          band={short ? null : band}
          approach={opened ? 1 : trackOf(year) / trackOf(START_YEAR)}
          onReady={onMapReady}
        />}

        {/* Quiet ground under the words; the map keeps the rest of the screen. */}
        <div
          className={cn(
            "pointer-events-none absolute inset-0 transition-opacity duration-500 light:hidden",
            "bg-[linear-gradient(90deg,rgb(var(--shade)/0.86)_0%,rgb(var(--shade)/0.62)_26%,transparent_52%),linear-gradient(0deg,rgb(var(--shade)/0.94)_0%,rgb(var(--shade)/0.7)_18%,transparent_40%)]",
            "max-lg:bg-[linear-gradient(0deg,rgb(var(--shade)/0.97)_0%,rgb(var(--shade)/0.9)_44%,transparent_64%)]",
            dive && "opacity-0",
          )}
          aria-hidden
        />

        {/* Capitals on the map */}
        <div className={cn("absolute inset-0 transition-opacity duration-300", dive && "opacity-0")}>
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
                      // On the tour the camera is close enough for the words to be in the way of the rest.
                      seat.lon > 90 || (seat.lon < 77 && seat.lon > 72 && !(playing && wide)) ? "right-8 origin-right lg:right-12" : "left-8 origin-left lg:left-12",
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

        {dive ? (
          <button
            type="button"
            autoFocus
            onClick={() => land(false)}
            className="absolute inset-0 z-30 flex cursor-default touch-none flex-col items-center justify-end gap-1 bg-[linear-gradient(0deg,rgb(7_10_31/0.78),rgb(7_10_31/0.45)_20%,transparent_44%)] pb-[max(2.5rem,8svh)] motion-safe:animate-[scrim-in_700ms_ease-out_300ms_both] text-center outline-none"
          >
            <span className="font-title text-[clamp(3rem,2rem+5vw,7rem)] leading-none text-[#FFF6E5] [text-shadow:0_2px_4px_rgb(7_10_31/0.6),0_0_40px_rgb(7_10_31/0.75)] motion-safe:animate-[title-rise_900ms_var(--ease-page)_500ms_both]">
              {dive.place}
            </span>
            <span className="text-[1rem] font-medium text-[#FFF6E5] [text-shadow:0_1px_3px_rgb(7_10_31/0.9),0_0_12px_rgb(7_10_31/0.8)] motion-safe:animate-[title-rise_900ms_var(--ease-page)_800ms_both]">
              {wide ? "Move the mouse to look around. Click to skip" : "Tap to skip"}
            </span>
          </button>
        ) : null}

        {/* The question and its answer */}
        <div
          className={cn(
            "page-shell pointer-events-none relative z-20 flex flex-1 flex-col justify-end px-4 pt-20 max-lg:portrait:pt-[min(19.5rem,40svh)] lg:short:pt-16 transition-opacity duration-300 sm:px-6 lg:justify-center",
            dive && "opacity-0",
          )}
        >
          <div ref={words} className="pointer-events-auto max-w-[34rem] 3xl:max-w-[44rem] light:max-lg:portrait:-mx-4 light:max-lg:portrait:max-w-none light:max-lg:portrait:rounded-t-[1.5rem] light:max-lg:portrait:border-t light:max-lg:portrait:border-line light:max-lg:portrait:bg-limewash light:max-lg:portrait:px-4 light:max-lg:portrait:pt-5 light:sm:max-lg:portrait:-mx-6 light:sm:max-lg:portrait:px-6">
            <div className="relative">
            <h1 id="voyage-title" className="font-display">
              <span className="block text-[clamp(1.15rem,1rem+0.6vw,1.75rem)] font-semibold leading-tight">Who ruled in</span>
              <span className="font-title mt-1 flex items-baseline gap-[0.12em] text-[min(clamp(4.5rem,2rem+9vw,13rem),21svh)] lg:short:text-[16svh] leading-[0.86] tabular-nums tracking-[-0.02em]">
                {Math.abs(year)}
                <span className="text-[0.3em] tracking-normal text-gold-ink">{year < 0 ? "BCE" : "CE"}?</span>
              </span>
            </h1>
            {onTimeline ? phonePlay : null}
            </div>
            {/* From the paintings the reader knows what this is, and the map needs the room. */}
            {onTimeline ? null : (
              <p className={cn("mt-1 text-[1rem] font-medium leading-snug text-gold-ink sm:text-[1.125rem] lg:mt-3 lg:short:mt-1 [@media(max-height:520px)]:hidden", curtain)}>
                Stories from India&apos;s past. Pick a year to begin.
              </p>
            )}

            <ul className={cn("scrollbar-none -mx-4 mt-4 flex gap-2 overflow-x-auto px-4 sm:-mx-6 sm:px-6 lg:mx-0 lg:mt-6 lg:short:mt-3 lg:flex-wrap lg:overflow-visible lg:px-0", curtain, !opened && "h-11 lg:h-24 lg:overflow-hidden", playing && "lg:flex-nowrap lg:overflow-x-auto")} aria-label="Empires ruling in this year">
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

            {told ? (
              <p
                key={told.id}
                className={cn(
                  "mt-4 line-clamp-3 min-h-[2lh] max-w-[46ch] text-[1rem] leading-relaxed text-on-dark max-lg:portrait:[@media(max-height:780px)]:hidden sm:text-[1.1875rem] lg:mt-6 lg:short:mt-3 3xl:text-[1.35rem] [@media(max-height:520px)]:hidden",
                  curtain,
                  playing && "motion-safe:animate-[title-rise_600ms_var(--ease-page)_both]",
                )}
              >
                {told.description}
              </p>
            ) : null}
            <div className={cn("mt-4 flex flex-wrap items-center gap-3 lg:mt-6 lg:short:mt-3", curtain)}>
              {told ? (
                <Link
                  href={`/empires/${told.id}/`}
                  onClick={(e) => enter(told, e)}
                  className={cn(buttonVariants({ variant: "primary", size: "lg" }), "max-[24rem]:px-4")}
                >
                  Fly to {SEATS[told.id]?.place ?? shortName(told.name)}
                </Link>
              ) : null}
              {onTimeline ? (
                <button type="button" onClick={onTimeline} className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "px-5 bg-indigo-night/60 max-[24rem]:px-4")}>
                  <GalleryVertical className="size-5" aria-hidden />
                  {/* Beside a long capital's name the narrowest phones have room for the icon only. */}
                  <span className="max-[24rem]:sr-only">Paintings</span>
                </button>
              ) : (
                playButton
              )}
              {/* The paintings screen already offers it, and here the timeline needs the room. */}
              {onTimeline ? null : <ResumeLink />}
            </div>
          </div>
        </div>

        <div
          ref={timeline}
          className={cn(
            // A hair short of solid. Behind a fully solid panel Chrome skips the map's
            // hidden strip, but counts it from the wrong end and cuts off the north.
            "relative z-20 transition-opacity duration-300 light:border-line light:bg-limewash/99 light:lg:mt-5 light:lg:border-t",
            dive && "opacity-0",
          )}
        >
        {wide ? <div className={curtain}>{otherTimes}</div> : null}
        <div className="page-shell mt-5 flex items-start gap-3 px-4 pb-4 sm:gap-5 sm:px-6 lg:mt-4 lg:pb-5">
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
export function shortName(name: string): string {
  const inner = name.match(/\((.+)\)/)?.[1];
  return inner ?? name.replace(/\s+(Empire|Dynasty|Kingdom|Kingdoms)$/i, "");
}
