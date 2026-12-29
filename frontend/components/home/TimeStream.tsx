"use client";

import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ChevronUp, Pause, Play } from "lucide-react";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { useReducedMotionPref } from "@/hooks/useReducedMotionPref";
import { LanguageButton } from "@/components/layout/LanguageButton";
import { BrandMark } from "@/components/brand/BrandMark";
import { ResumeLink } from "@/components/home/ResumeLink";
import { TimeFlight } from "@/components/home/TimeFlight";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { CompassGlyph } from "@/components/icons/Glyphs";
import { buttonVariants } from "@/components/ui/button";
import { eraBand, formatYear, parseEra, TALL, tallArt } from "@/lib/empires";
import { SEATS, emblemInk } from "@/lib/geo";
import { prefetchEmpireDetail } from "@/lib/api";
import { useThemeStore } from "@/stores/themeStore";
import { shouldTravel, useTravelStore } from "@/stores/travelStore";
import { FIRST_YEAR, hasSeenOpening, rememberOpening, useVoyageStore } from "@/stores/voyageStore";
import { cn, shortName } from "@/lib/utils";
import { useLanguageStore, useSay } from "@/stores/languageStore";

/** The tour gives every empire two seconds, the flight there included. */
const STOP_MS = 2000;
const FLIGHT_MS = 1000;
/** The camera goes into the painting before its page opens over it. */
const DIVE_LEAD_MS = 420;
/** The first visit falls back through time to the oldest city. */
const FALL_MS = 3200;

/** A capital painted tall, its roofs just under the year. If it cannot come, the empire's own colour stands in. */
function Painting({ empire, eager }: { empire: LiveEmpire; eager: boolean }) {
  const [lost, setLost] = useState(false);
  if (lost) return null;
  return (
    <Image
      src={tallArt(empire.imageUrl!)}
      alt=""
      fill
      // Ready-made at the right size: resizing on request takes the server seconds, and a tour asks for them all.
      unoptimized
      loading={eager ? "eager" : "lazy"}
      onError={() => setLost(true)}
      className="object-cover"
      draggable={false}
    />
  );
}

/**
 * Home on a phone. Each empire fills the screen; a swipe up is a step forward
 * in time. The year stands in the open sky over the roofs, and rolls as the
 * thumb moves. The paintings sit still behind an ordinary scrolling list, which
 * drives them: so flicks, screen readers and keyboards all work as they do
 * anywhere else.
 */
export function TimeStream({
  empires,
  active,
  onMap,
}: {
  empires: LiveEmpire[];
  /** False in the server's page, which may turn out to be on a wide screen: it must not move the map's year. */
  active: boolean;
  onMap: () => void;
}) {
  const say = useSay();
  const stops = useMemo(
    () => empires.flatMap((empire) => {
      const era = parseEra(empire.timePeriod);
      return era && empire.imageUrl ? [{ empire, era }] : [];
    }),
    [empires],
  );
  const reduceMotion = useReducedMotionPref();
  const router = useRouter();
  const depart = useTravelStore((s) => s.depart);
  const { selectedId, select, setYear, setOpened } = useVoyageStore();
  const stage = useRef<HTMLDivElement>(null);
  const scroller = useRef<HTMLDivElement>(null);
  const digits = useRef<HTMLSpanElement>(null);
  const age = useRef<HTMLSpanElement>(null);
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  /** The rail is under a thumb. */
  const [held, setHeld] = useState(false);
  const [falling, setFalling] = useState(false);
  /** The 3D stage is drawing; the plain one under it rests. */
  const [flying, setFlying] = useState(false);
  const [diving, setDiving] = useState(false);
  const place = useRef(0);
  const yearNow = useRef(FIRST_YEAR);
  const light = useThemeStore((s) => s.theme === "light");
  const flights = useMemo(
    () => stops.map(({ empire, era }) => ({
      id: empire.id,
      image: tallArt(empire.imageUrl!),
      color: empire.color ?? "#FFB627",
      year: era.start,
      band: eraBand(empire.timePeriod) ?? ("medieval" as const),
    })),
    [stops],
  );

  const showYear = useCallback((year: number) => {
    yearNow.current = year;
    if (digits.current) digits.current.textContent = String(Math.max(1, Math.abs(Math.round(year))));
    if (age.current) age.current.textContent = useLanguageStore.getState().say(year < 0 ? "BCE" : "CE");
  }, []);

  /** Everything that follows the thumb, written straight to the page. */
  const paint = useCallback(() => {
    const el = scroller.current;
    if (!el || !stage.current || !el.clientHeight) return;
    const down = el.scrollTop / el.clientHeight;
    const at = Math.min(stops.length - 1, Math.max(0, down));
    place.current = at;
    const from = Math.floor(at);
    const part = at - from;
    stage.current.querySelectorAll<HTMLElement>("[data-stop]").forEach((layer) => {
      const away = Number(layer.dataset.stop) - at;
      layer.style.setProperty("--away", String(away));
      // The next painting washes up over this one from the foot of the screen.
      layer.style.setProperty("--wash", String(away <= 0 ? 1 : Math.max(0, 1 - away)));
      layer.style.visibility = away > -1 && away < 1 ? "visible" : "hidden";
    });
    // Words leave before they would cross the year.
    el.querySelectorAll<HTMLElement>(":scope > ol > li").forEach((li, i) => {
      li.style.opacity = String(Math.max(0, 1 - Math.abs(i - down) * 4));
    });
    // The ground thins while a gate goes by; the words are already gone.
    const mid = Math.abs(at - Math.round(at));
    stage.current.style.setProperty("--gone", String(Math.min(1, Math.max(0, (mid - 0.24) / 0.16))));
    const a = stops[from].era.start;
    const b = stops[Math.min(stops.length - 1, from + 1)].era.start;
    showYear(a + (b - a) * part * part * (3 - 2 * part));
    setIndex(Math.round(at));
  }, [stops, showYear]);

  const goTo = useCallback(
    (i: number, smooth: boolean) => {
      const el = scroller.current;
      el?.scrollTo({ top: i * el.clientHeight, behavior: smooth && !reduceMotion ? "smooth" : "instant" });
    },
    [reduceMotion],
  );

  // Coming back from an empire, or from the map, lands on the painting that was left.
  const landed = useRef(false);
  useEffect(() => {
    if (!active || landed.current) return;
    landed.current = true;
    goTo(Math.max(0, stops.findIndex((s) => s.empire.id === selectedId)), false);
    paint();
  }, [active, goTo, paint, selectedId, stops]);

  useEffect(() => {
    const el = scroller.current;
    if (!el) return;
    let raf = 0;
    const onScroll = () => {
      raf ||= requestAnimationFrame(() => {
        raf = 0;
        paint();
      });
    };
    el.addEventListener("scroll", onScroll, { passive: true });
    // Turning the phone or hiding the browser's bar changes how tall a stop is.
    let tall = el.clientHeight;
    const ro = new ResizeObserver(() => {
      if (!el.clientHeight || el.clientHeight === tall) return;
      const at = Math.round(el.scrollTop / tall);
      tall = el.clientHeight;
      el.scrollTo({ top: at * tall, behavior: "instant" });
      paint();
    });
    ro.observe(el);
    return () => {
      cancelAnimationFrame(raf);
      el.removeEventListener("scroll", onScroll);
      ro.disconnect();
    };
  }, [paint]);

  // Nothing waits for this: the page under it is whole, and a touch ends it.
  useEffect(() => {
    if (!active) return;
    setOpened();
    if (hasSeenOpening()) return;
    rememberOpening();
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches || (scroller.current?.scrollTop ?? 0) > 0) return;
    const now = new Date().getFullYear();
    const first = stops[0]?.era.start ?? FIRST_YEAR;
    let raf = 0;
    let begun = 0;
    const end = () => {
      cancelAnimationFrame(raf);
      setFalling(false);
      paint();
      window.removeEventListener("pointerdown", end);
      window.removeEventListener("keydown", end);
    };
    const step = (time: number) => {
      if (!begun) {
        begun = time;
        setFalling(true);
      }
      const x = Math.min(1, (time - begun) / FALL_MS);
      if (x === 1) return end();
      showYear(now + (first - now) * (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(2 - 2 * x, 3) / 2));
      raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    window.addEventListener("pointerdown", end);
    window.addEventListener("keydown", end);
    return end;
    // Once per visit, whatever arrives from the server meanwhile.
  }, [active]); // eslint-disable-line react-hooks/exhaustive-deps

  /** Each capital is drawn as large as fits, whole, between the foot of the year and its own words. */
  const fit = useCallback(() => {
    const el = scroller.current;
    const year = stage.current?.querySelector<HTMLElement>(".stream-year");
    if (!el || !stage.current || !year || !el.clientHeight) return;
    const [w, h] = [el.clientWidth, el.clientHeight];
    const size = parseFloat(getComputedStyle(year).fontSize);
    const roof = year.offsetTop + size * 0.82 + h * 0.025;
    const stands = el.querySelectorAll<HTMLElement>(":scope > ol > li");
    stage.current.querySelectorAll<HTMLElement>("[data-stop]").forEach((layer) => {
      const stop = stands[Number(layer.dataset.stop)];
      const words = stop?.querySelector(".stream-words");
      if (!words) return;
      const foot = words.getBoundingClientRect().top - stop.getBoundingClientRect().top - h * 0.02;
      // Never so small that the picture would stop short of the screen's edges.
      const tall = Math.max((foot - roof) / (TALL.foot - TALL.roof), (w * 1.02) / TALL.aspect, (roof * 1.04) / TALL.roof, ((h - roof) * 1.02) / (1 - TALL.roof));
      layer.style.setProperty("--art-h", `${tall}px`);
      layer.style.setProperty("--art-top", `${roof - tall * TALL.roof}px`);
    });
  }, []);

  // The words change height as fonts and the way back to a story arrive.
  useEffect(() => {
    const el = scroller.current;
    if (!el || !active) return;
    const ro = new ResizeObserver(fit);
    ro.observe(el);
    el.querySelectorAll(".stream-words, .stream-extra").forEach((part) => ro.observe(part));
    return () => ro.disconnect();
  }, [active, fit, stops]);

  // A long jump mounts paintings after its only scroll event, so place them here
  // too. The ground rises to meet however many lines this empire's words take.
  useLayoutEffect(() => {
    if (!active) return;
    paint();
    fit();
    const words = scroller.current?.querySelectorAll<HTMLElement>(".stream-words")[index];
    const stop = words?.closest("li");
    if (words && stop) stage.current?.style.setProperty("--words", `${Math.round(stop.getBoundingClientRect().bottom - words.getBoundingClientRect().top)}px`);
  }, [active, index, paint, fit]);

  const here = stops[index];
  useEffect(() => {
    if (!active || !here || !landed.current) return;
    select(here.empire.id);
    // The map opens on the same moment.
    setYear(here.era.start + Math.min(25, (here.era.end - here.era.start) / 4));
  }, [active, here?.empire.id]); // eslint-disable-line react-hooks/exhaustive-deps

  // The tour moves the list itself: browsers scroll too fast for a gate to be seen going by.
  useEffect(() => {
    const el = scroller.current;
    if (!playing || !el) return;
    let raf = 0;
    let to = Math.round(place.current) + 1;
    if (to >= stops.length) {
      el.scrollTo({ top: 0, behavior: "instant" });
      to = 1;
    }
    let from = to - 1;
    let begun = 0;
    // Snapping would pull each step of the flight back to where it began.
    el.style.scrollSnapType = "none";
    const step = (now: number) => {
      raf = requestAnimationFrame(step);
      begun ||= now;
      const x = Math.min(1, (now - begun) / FLIGHT_MS);
      if (from !== to) {
        el.scrollTop = (from + (to - from) * (x < 0.5 ? 2 * x * x : 1 - 2 * (1 - x) ** 2)) * el.clientHeight;
        if (x === 1) from = to;
      }
      if (now - begun < STOP_MS) return;
      if (to >= stops.length - 1) return setPlaying(false);
      begun += STOP_MS;
      to++;
    };
    raf = requestAnimationFrame(step);
    return () => {
      cancelAnimationFrame(raf);
      el.style.scrollSnapType = "";
    };
  }, [playing, stops.length]);
  const togglePlay = () => setPlaying((v) => !v);

  // Back from the page that was entered, the painting is where it was.
  const leaving = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => () => {
    if (leaving.current) clearTimeout(leaving.current);
  }, []);
  const enter = (empire: LiveEmpire, event: React.MouseEvent) => {
    prefetchEmpireDetail(empire.id);
    if (!shouldTravel(event) || !empire.imageUrl) return;
    event.preventDefault();
    if (diving) return;
    const image = tallArt(empire.imageUrl);
    const box = event.currentTarget.getBoundingClientRect();
    const href = `/empires/${empire.id}/`;
    router.prefetch(href);
    if (!flying) {
      depart({ href, image, origin: { kind: "point", x: box.left + box.width / 2, y: box.top + box.height / 2 } });
      return;
    }
    setDiving(true);
    leaving.current = setTimeout(() => {
      depart({ href, image, origin: { kind: "point", x: window.innerWidth / 2, y: window.innerHeight * 0.44 } });
    }, DIVE_LEAD_MS);
  };

  // The rail: a thumb slides along the empires, evenly spaced however long they lasted.
  const rail = useRef<HTMLDivElement>(null);
  const pull = (clientY: number) => {
    const box = rail.current!.getBoundingClientRect();
    const i = Math.round(((clientY - box.top) / box.height) * (stops.length - 1));
    const next = Math.min(stops.length - 1, Math.max(0, i));
    if (next !== index) {
      goTo(next, false);
      navigator.vibrate?.(4);
    }
  };
  const onRailKey = (e: React.KeyboardEvent) => {
    const last = stops.length - 1;
    const to: Record<string, number> = { ArrowDown: index + 1, ArrowRight: index + 1, ArrowUp: index - 1, ArrowLeft: index - 1, PageDown: index + 5, PageUp: index - 5, Home: 0, End: last };
    if (!(e.key in to)) return;
    e.preventDefault();
    setPlaying(false);
    goTo(Math.min(last, Math.max(0, to[e.key])), false);
  };

  if (!here) return null;
  return (
    <section
      aria-labelledby="stream-title"
      data-falling={falling || undefined}
      data-flying={flying || undefined}
      data-diving={diving || undefined}
      className="stream on-dark relative isolate -mt-16 phone:mt-0 h-[calc(100svh-var(--dock))] min-h-[32rem] overflow-hidden bg-indigo-night text-on-dark"
    >
      <h1 id="stream-title" className="sr-only">{say("Stories from India's past, in the order of time")}</h1>

      <div ref={stage} className="stream-stage film-grain" aria-hidden>
        {stops.map(({ empire }, i) =>
          Math.abs(i - index) > 2 ? null : (
            <div key={empire.id} data-stop={i} className="stream-stop" style={{ "--tint": empire.color, "--away": i, "--wash": i ? 0 : 1, zIndex: i * 2, visibility: i ? "hidden" : undefined } as React.CSSProperties}>
              <div className="stream-art">
                <Painting empire={empire} eager={i < index + 2} />
              </div>
            </div>
          ),
        )}
        <div className="stream-dusk" />
        <p className="stream-year over-art font-title">
          <span ref={digits} className="tabular-nums">{Math.abs(stops[0].era.start)}</span>
          <span ref={age} className="stream-age">{stops[0].era.start < 0 ? "BCE" : "CE"}</span>
        </p>
        {active && !reduceMotion ? (
          <TimeFlight stops={flights} place={place} fallingYear={yearNow} falling={falling} diving={diving} light={light} onLive={setFlying} />
        ) : null}
        <div className="stream-ground" />
      </div>

      <div
        ref={scroller}
        className="scrollbar-none absolute inset-0 z-10 touch-pan-y snap-y snap-mandatory overflow-y-auto"
        onPointerDown={() => setPlaying(false)}
        onWheel={() => setPlaying(false)}
      >
        <ol>
          {stops.map(({ empire, era }, i) => (
            <li key={empire.id} className="flex h-[calc(100svh-var(--dock))] min-h-[32rem] snap-start snap-always flex-col justify-end px-5 pb-5 pr-16" data-here={i === index || undefined}>
              <div className="stream-words">
                <p className="flex items-center gap-2 text-[1rem] font-semibold">
                  <span style={{ color: emblemInk(empire.color) }}>
                    <EmpireEmblem id={empire.id} className="size-6" />
                  </span>
                  {say("From {0} till {1}", formatYear(era.start), era.end > 0 ? `${era.end} CE` : formatYear(era.end))}
                </p>
                <h2 className={cn("font-title mt-2 text-balance", shortName(empire.name).length > 11 ? "text-[clamp(2rem,10vw,3rem)]" : "text-[clamp(2.4rem,12vw,3.6rem)]", "leading-[1.02]")}>{say(shortName(empire.name))}</h2>
                <p className="stream-blurb mt-2 max-w-[36ch] text-pretty text-[1.0625rem] leading-normal">{say(empire.description ?? "")}</p>
              </div>
              <div className="mt-4 flex items-center gap-3">
                <Link
                  href={`/empires/${empire.id}/`}
                  onClick={(e) => enter(empire, e)}
                  tabIndex={i === index ? undefined : -1}
                  className={cn(buttonVariants({ variant: "primary", size: "lg" }), "min-w-0 flex-1 px-4")}
                >
                  <span className="truncate">{say("Enter {0}", SEATS[empire.id]?.place ?? shortName(empire.name))}</span>
                </Link>
                <button
                  type="button"
                  onClick={onMap}
                  tabIndex={i === index ? undefined : -1}
                  aria-label={say("See {0} on the map", shortName(empire.name))}
                  className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "w-14 shrink-0 bg-indigo-night/45 px-0 backdrop-blur-sm")}
                >
                  <CompassGlyph className="size-6" />
                </button>
              </div>
              {i === 0 ? (
                <div className="stream-extra mt-3 flex min-h-11 flex-col items-start gap-3">
                  <ResumeLink />
                  <span className="stream-hint inline-flex items-center gap-2 text-[1rem] font-semibold">
                    <ChevronUp className="size-5" aria-hidden />
                    {say("Swipe up through time")}
                  </span>
                </div>
              ) : null}
            </li>
          ))}
        </ol>
      </div>

      <p className="over-art pointer-events-none absolute left-5 top-4 z-20 flex items-center gap-2.5 font-display text-[1.125rem] font-bold leading-none text-on-dark">
        <BrandMark className="size-8" />
        <span className="[:lang(ta)_&]:whitespace-nowrap [:lang(ta)_&]:text-[0.8125rem]">{say("Tales of Indian Empires")}</span>
      </p>
      <LanguageButton className="over-art absolute right-2 top-2.5 z-20 text-on-dark" />

      <div className="stream-rail absolute bottom-5 right-0 z-20 flex w-14 flex-col items-center gap-3">
        <div
          ref={rail}
          role="slider"
          tabIndex={0}
          aria-label={say("Travel through time")}
          aria-orientation="vertical"
          aria-valuemin={1}
          aria-valuemax={stops.length}
          aria-valuenow={index + 1}
          aria-valuetext={say("{0}, from {1}", here.empire.name, formatYear(here.era.start))}
          onKeyDown={onRailKey}
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
            setPlaying(false);
            setHeld(true);
            pull(e.clientY);
          }}
          onPointerMove={(e) => held && pull(e.clientY)}
          onPointerUp={() => setHeld(false)}
          onPointerCancel={() => setHeld(false)}
          className="relative flex h-[38svh] w-14 touch-none select-none flex-col items-center justify-between rounded-full"
        >
          {stops.map(({ empire }, i) => (
            <span
              key={empire.id}
              aria-hidden
              className={cn("block h-[3px] rounded-full transition-[width,background-color] duration-300 ease-page", i === index ? "w-7 bg-turmeric" : Math.abs(i - index) === 1 ? "w-4 bg-on-dark" : "w-2.5 bg-on-dark/75")}
            />
          ))}
          {held ? (
            <span
              aria-hidden
              className="pointer-events-none absolute right-14 -translate-y-1/2 whitespace-nowrap rounded-full bg-paper px-4 py-2 font-display text-[1.0625rem] font-semibold text-ink shadow-float"
              style={{ top: `${(index / (stops.length - 1)) * 100}%` }}
            >
              {say(shortName(here.empire.name))}
            </span>
          ) : null}
        </div>
        {reduceMotion ? null : (
          <button
            type="button"
            onClick={togglePlay}
            aria-label={playing ? say("Pause the tour") : say("Play the tour")}
            className="grid size-11 place-items-center rounded-full border border-tint/25 bg-indigo-night/45 backdrop-blur-sm transition active:scale-95"
          >
            {playing ? <Pause className="size-5 fill-current" aria-hidden /> : <Play className="ml-0.5 size-5 fill-current" aria-hidden />}
          </button>
        )}
      </div>
      <p className="sr-only" aria-live="polite">{say(here.empire.name)}</p>
    </section>
  );
}
