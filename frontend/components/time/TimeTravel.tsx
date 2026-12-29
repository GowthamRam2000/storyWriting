"use client";

import { memo, useCallback, useEffect, useMemo, useRef, useState, type MouseEvent } from "react";
import Link from "next/link";
import { ChevronDown, Ship } from "lucide-react";
import { useLiveEmpires, type LiveEmpire } from "@/hooks/useLiveEmpires";
import { useMediaQuery } from "@/hooks/useMediaQuery";
import { useReducedMotionPref } from "@/hooks/useReducedMotionPref";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { buttonVariants } from "@/components/ui/button";
import { World3D } from "@/components/world/World3D";
import { lanesIn } from "@/components/world/ships";
import { FlightTitle, useCapitalFlight, warmCapital } from "@/components/world/useCapitalFlight";
import { ERA_BANDS, byEra, eraBand, parseEra, type EraBand } from "@/lib/empires";
import { REACH, SEATS, emblemInk, moodOf } from "@/lib/geo";
import { cn, shortName } from "@/lib/utils";
import { FIRST_YEAR, LAST_YEAR, trackOf, useVoyageStore } from "@/stores/voyageStore";
import { useSay } from "@/stores/languageStore";

const HEADER_PX = 64;

const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

interface Stop {
  empire: LiveEmpire;
  start: number;
  end: number;
  /** The first empire of an age carries that age's anchor. */
  opens: EraBand | null;
}

/** How much of its widest reach an empire has in a year: small at first, whole at its height, smaller again at the end. */
function reachIn({ empire, start, end }: Stop, year: number): number {
  if (year < start || year > end) return 0;
  const [from, to] = REACH[empire.id]?.height ?? [start, end];
  if (year < from) return 0.38 + 0.62 * smooth(start, from, year);
  return year > to ? 1 - 0.6 * smooth(to, end, year) : 1;
}

/**
 * Twenty-five centuries as one long page. It scrolls like any other: where the
 * reader is in the list decides the year, and the map behind follows. The list
 * itself is plain text and links, so it reads the same without the map.
 */
export function TimeTravel() {
  const say = useSay();
  const { empires } = useLiveEmpires();
  const stops = useMemo(() => {
    const seen = new Set<EraBand>();
    return byEra(empires).flatMap((empire): Stop[] => {
      const era = parseEra(empire.timePeriod);
      if (!era) return [];
      const band = eraBand(empire.timePeriod);
      const opens = band && !seen.has(band) ? band : null;
      if (band) seen.add(band);
      return [{ empire, start: era.start, end: era.end, opens }];
    });
  }, [empires]);

  const year = useVoyageStore((s) => s.year);
  const { setYear, setOpened, setTimeScroll } = useVoyageStore.getState();
  const [index, setIndex] = useState(0);
  const { dive, enter, land } = useCapitalFlight();
  const wide = useMediaQuery("(min-width: 64rem)");
  const reduceMotion = useReducedMotionPref();
  const list = useRef<HTMLOListElement>(null);
  const markers = useRef(new Map<string, HTMLElement>());
  const flying = dive !== null;
  const leave = useCallback(
    (empire: LiveEmpire, event: MouseEvent) => {
      setTimeScroll(window.scrollY);
      enter(empire, event);
    },
    // `enter` is new on every frame of a scroll; it only reads what is set before the click.
    [setTimeScroll], // eslint-disable-line react-hooks/exhaustive-deps
  );

  // The browser's own memory of the place is lost: the page behind is short while this one loads.
  useEffect(() => {
    const { timeScroll } = useVoyageStore.getState();
    if (!timeScroll) return;
    // After the router has had its own say.
    const go = setTimeout(() => {
      window.scrollTo({ top: timeScroll, behavior: "instant" });
      setTimeScroll(0);
    }, 60);
    return () => clearTimeout(go);
  }, [setTimeScroll]);

  const years = useMemo(() => [FIRST_YEAR, ...stops.map((s) => s.start), LAST_YEAR], [stops]);
  useEffect(() => {
    if (flying) return;
    let raf = 0;
    const read = () => {
      raf = 0;
      const sections = list.current?.children;
      if (!sections?.length) return;
      const middle = window.innerHeight / 2;
      const boxes = Array.from(sections, (el) => el.getBoundingClientRect());
      const centre = (i: number) => boxes[i].top + boxes[i].height / 2;
      let i = 0;
      while (i < boxes.length - 2 && centre(i + 1) <= middle) i++;
      const along = Math.min(1, Math.max(0, (middle - centre(i)) / Math.max(1, centre(i + 1) - centre(i))));
      // The year rests while an empire is being read, and runs in between.
      setYear(years[i] + (years[i + 1] - years[i]) * smooth(0.12, 0.88, along));
      setIndex(along > 0.5 ? i + 1 : i);
      boxes.forEach((box, k) => {
        const words = sections[k].firstElementChild as HTMLElement | null;
        // Gone before they reach the year above them.
        if (words) words.style.opacity = String(1 - smooth(0.16, 0.42, Math.abs(centre(k) - middle) / box.height));
      });
    };
    const onScroll = () => {
      raf ||= requestAnimationFrame(read);
    };
    setOpened();
    read();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    };
  }, [years, flying, setYear, setOpened]);

  // On a phone a swipe always settles on an empire. The footer is a stop too, or it could not be reached.
  // Safari's looser "proximity" lets go halfway between two; it is kept for a mouse wheel in a narrow window.
  useEffect(() => {
    if (wide || reduceMotion) return;
    const root = document.documentElement;
    const footer = document.querySelector<HTMLElement>("body footer");
    root.style.scrollSnapType = window.matchMedia("(pointer: coarse)").matches ? "y mandatory" : "y proximity";
    if (footer) footer.style.scrollSnapAlign = "end";
    return () => {
      root.style.scrollSnapType = "";
      if (footer) footer.style.scrollSnapAlign = "";
    };
  }, [wide, reduceMotion]);

  const stage = useRef<HTMLDivElement>(null);
  const clock = useRef<HTMLDivElement>(null);
  const [band, setBand] = useState<{ top: number; bottom: number } | null>(null);
  useEffect(() => {
    const el = stage.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setBand(wide ? { top: HEADER_PX + 84, bottom: Math.round(el.clientHeight * 0.97) } : { top: HEADER_PX, bottom: clock.current?.offsetTop ?? el.clientHeight * 0.43 }));
    ro.observe(el);
    return () => ro.disconnect();
  }, [wide]);

  const current = stops[index - 1] ?? null;
  const age = eraBand(year < 0 ? `${-year} BCE` : say("{0} CE", year));
  const ages = useRef<HTMLUListElement>(null);
  // Tamil names of the ages are wider than a phone, so the row follows the one being passed.
  useEffect(() => {
    const row = ages.current;
    const chip = row?.querySelector<HTMLElement>("[aria-current]");
    if (row && chip) row.scrollTo({ left: chip.offsetLeft - (row.clientWidth - chip.offsetWidth) / 2, behavior: "smooth" });
  }, [age]);
  const lanes = lanesIn(year);
  const newest = lanes[lanes.length - 1];

  return (
    <main className="on-dark relative -mt-16 flex-1 bg-indigo-night text-on-dark phone:mt-0">
      <div ref={stage} className="sticky top-0 h-svh overflow-hidden phone:h-[calc(100lvh-var(--dock))]">
        {stops.length ? (
          <World3D
            fires={stops.map((s) => {
              const reach = reachIn(s, year);
              return { id: s.empire.id, color: s.empire.color, power: reach ? 0.3 : 0, reach };
            })}
            mood={moodOf(year)}
            spin={trackOf(year) * 4.1}
            focusId={current?.empire.id ?? null}
            dive={dive}
            onLanded={land}
            markers={markers}
            shift={wide ? { x: 0.17, y: 0 } : { x: 0, y: -0.25 }}
            band={band}
            seaYear={year}
          />
        ) : null}
        <div
          className={cn(
            "pointer-events-none absolute inset-0 transition-opacity duration-500 light:hidden",
            "bg-[linear-gradient(90deg,rgb(var(--shade)/0.86)_0%,rgb(var(--shade)/0.6)_26%,transparent_52%)]",
            "max-lg:bg-[linear-gradient(0deg,rgb(var(--shade)/0.97)_0%,rgb(var(--shade)/0.92)_48%,transparent_66%)]",
            flying && "opacity-0",
          )}
          aria-hidden
        />
        {/* By day the words stand on paper, or on a wide screen in a clearing in the sea. */}
        <div className={cn("pointer-events-none absolute inset-0 hidden bg-[linear-gradient(0deg,var(--color-limewash)_54%,transparent_63%)] transition-opacity duration-500 light:block lg:bg-[linear-gradient(90deg,rgb(199_233_243/0.94)_0%,rgb(199_233_243/0.86)_24%,transparent_48%)]", flying && "opacity-0")} aria-hidden />
        <div className={cn("pointer-events-none absolute inset-0 transition-opacity duration-300", flying && "opacity-0")} aria-hidden>
          {stops.map(({ empire, start, end }) => {
            const seat = SEATS[empire.id];
            const here = empire.id === current?.empire.id;
            const lit = year >= start && year <= end;
            return seat ? (
              // The words beside the map hold the same link, in reading order.
              <Link
                key={empire.id}
                href={`/empires/${empire.id}/`}
                prefetch={false}
                tabIndex={-1}
                onPointerEnter={() => warmCapital(empire.id)}
                onClick={(e) => leave(empire, e)}
                ref={(el) => {
                  if (el) markers.current.set(empire.id, el);
                  else markers.current.delete(empire.id);
                }}
                className={cn("group invisible absolute left-0 top-0 size-0 transition-opacity duration-700", lit && !flying ? "pointer-events-auto opacity-100" : "opacity-0", here && "z-10")}
              >
                <span className="absolute size-11 -translate-x-1/2 -translate-y-1/2" />
                <span
                  className={cn("absolute grid -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full border-2 border-current bg-indigo-night/85 transition-[width,height,scale] duration-500 ease-page group-hover:scale-115 light:bg-paper", here ? "size-12 lg:size-14" : "size-7")}
                  style={{ color: emblemInk(empire.color) }}
                >
                  <EmpireEmblem id={empire.id} className={here ? "size-8 lg:size-9" : "size-4"} />
                </span>
                {here ? (
                  <span className="absolute left-8 top-0 -translate-y-1/2 whitespace-nowrap font-display text-[1.0625rem] font-semibold rounded-full bg-indigo-night/85 px-2.5 py-0.5 light:bg-paper lg:left-10">
                    {say(seat.place)}
                  </span>
                ) : null}
              </Link>
            ) : null;
          })}
        </div>

        {/* The sky's clock: it follows the scroll, and says nothing the list does not. */}
        <div ref={clock} className={cn("page-shell absolute inset-x-0 top-[calc((100svh-var(--dock))*0.43)] max-lg:[@media(max-height:640px)]:top-[calc((100svh-var(--dock))*0.37)] px-4 transition-opacity duration-300 sm:px-6 lg:top-[calc(4rem+4svh)] max-lg:pt-5", flying && "opacity-0")} aria-hidden>
          <p className="font-title flex items-baseline gap-[0.12em] text-[clamp(3.75rem,18vw,5rem)] max-lg:[@media(max-height:640px)]:text-[3rem] leading-[0.9] tabular-nums tracking-[-0.02em] lg:text-[min(10vw,24svh)]">
            {Math.abs(year)}
            <span className="text-[0.3em] tracking-normal text-gold-ink">{say(year < 0 ? "BCE" : "CE")}</span>
          </p>
        </div>
        <p
          key={newest?.note}
          className={cn(
            "absolute right-4 max-lg:top-[calc(100svh-var(--dock)-0.5rem)] max-lg:-translate-y-full max-lg:[@media(max-height:640px)]:hidden flex max-w-[calc(100%-2rem)] items-center gap-2 rounded-full bg-indigo-night/70 px-3.5 py-1.5 text-[1rem] font-medium light:bg-paper max-lg:left-4 max-lg:w-fit sm:right-6 lg:bottom-6 motion-safe:animate-[scrim-in_700ms_ease-out_both]",
            (!newest || flying) && "hidden",
          )}
        >
          <Ship className="size-5 shrink-0 text-gold-ink" aria-hidden />
          {say(newest?.note ?? "")}
        </p>
      </div>

      <nav aria-label={say("Ages")} className={cn("pointer-events-none sticky top-16 z-20 -mt-[100svh] h-0 phone:top-2 phone:-mt-[calc(100lvh-var(--dock))]", flying && "invisible")}>
        <ul ref={ages} className="scrollbar-none page-shell relative pointer-events-auto flex gap-1 overflow-x-auto px-2 pt-2 [justify-content:safe_center] lg:[justify-content:safe_end] lg:px-6 lg:pt-4">
          {ERA_BANDS.map(({ id, label }) => (
            <li key={id}>
              <a
                href={`#${id}`}
                onClick={(e) => {
                  // Followed as a link it would add a history step the router cannot come back to.
                  const first = document.getElementById(id);
                  if (!first || e.metaKey || e.ctrlKey || e.shiftKey) return;
                  e.preventDefault();
                  first.scrollIntoView({ block: "center", behavior: reduceMotion ? "instant" : "smooth" });
                  first.focus({ preventScroll: true });
                }}
                aria-current={age === id ? "true" : undefined}
                className={cn(
                  "inline-flex min-h-11 items-center whitespace-nowrap rounded-full px-3 text-[1rem] font-semibold transition-colors duration-300 max-[24rem]:px-2",
                  age === id ? "bg-on-dark text-indigo-night" : "bg-indigo-night/60 text-on-dark hover:bg-indigo-raised light:bg-paper/80",
                )}
              >
                {say(label)}
              </a>
            </li>
          ))}
        </ul>
      </nav>

      <Chapters listRef={list} stops={stops} hidden={flying} onEnter={leave} wide={wide} />
      {dive ? (
        <div className="fixed inset-0 z-40">
          <FlightTitle place={dive.place} onSkip={() => land(false)} />
        </div>
      ) : null}
    </main>
  );
}

/** Kept apart from the year, which changes on every frame of a scroll. */
const Chapters = memo(function Chapters({
  listRef,
  stops,
  hidden,
  onEnter,
  wide,
}: {
  listRef: React.RefObject<HTMLOListElement | null>;
  stops: Stop[];
  hidden: boolean;
  onEnter: (empire: LiveEmpire, event: MouseEvent) => void;
  wide: boolean;
}) {
  const say = useSay();
  const stories = stops.reduce((sum, s) => sum + s.empire.liveStoryCount, 0);
  const section = "flex h-[100svh] snap-center flex-col justify-end pb-[calc(var(--dock)+4.25rem)] max-lg:[@media(max-height:640px)]:pb-[calc(var(--dock)+1rem)] lg:h-[88svh] lg:pb-[12svh]";
  const words = "pointer-events-auto max-w-[34rem] max-lg:min-h-[29svh]";
  return (
    <ol ref={listRef} className={cn("page-shell pointer-events-none relative z-10 px-4 transition-opacity duration-300 sm:px-6", hidden && "invisible opacity-0")}>
      <li className={section}>
        <div className={words}>
          <h1 className="font-display text-[clamp(1.6rem,1.2rem+1.6vw,2.6rem)] font-bold leading-tight">{say("Travel through twenty-five centuries")}</h1>
          <p className="mt-3 text-[1.0625rem] leading-relaxed md:max-lg:portrait:max-w-[25rem] lg:text-[1.1875rem]">
            {say("{0} and watch the empires rise, spread and fade. Each glow shows roughly how far an empire was felt. It is not a border.", wide ? say("Scroll") : say("Swipe up"))}
          </p>
          <ChevronDown className="mt-4 size-9 text-gold-ink motion-safe:animate-bounce motion-safe:[animation-iteration-count:4]" aria-hidden />
        </div>
      </li>
      {stops.map(({ empire, opens }) => (
        <li key={empire.id} id={opens ?? undefined} tabIndex={opens ? -1 : undefined} className={cn(section, "outline-none")}>
          <div className={words}>
            <h2 className="flex items-center gap-3 font-display text-[clamp(1.6rem,1.2rem+1.4vw,2.4rem)] font-bold leading-tight">
              <span style={{ color: emblemInk(empire.color) }}>
                <EmpireEmblem id={empire.id} className="size-9 shrink-0 lg:size-11" />
              </span>
              {say(empire.name)}
            </h2>
            <p className="mt-1.5 text-[1.0625rem] font-semibold text-gold-ink">{say(empire.timePeriod)}</p>
            <p className="mt-2 text-[1.0625rem] leading-relaxed lg:text-[1.1875rem]">{say(empire.description ?? "")}</p>
            <Link
              href={`/empires/${empire.id}/`}
              onClick={(e) => onEnter(empire, e)}
              className={cn(buttonVariants({ variant: "primary", size: "lg" }), "mt-4")}
            >
              {say("Fly to {0}", SEATS[empire.id]?.place ?? shortName(empire.name))}
            </Link>
          </div>
        </li>
      ))}
      {/* Ends exactly where the map behind it does. */}
      <li className={cn(section, "h-[calc(100lvh-var(--dock))] pb-[4.25rem] lg:h-svh")}>
        <div className={words}>
          <h2 className="font-display text-[clamp(1.6rem,1.2rem+1.4vw,2.4rem)] font-bold leading-tight">{say("You have come all the way")}</h2>
          <p className="mt-2 text-[1.0625rem] leading-relaxed lg:text-[1.1875rem]">
            {stories ? say("{0} empires, and {1} stories set in them.", stops.length, stories) : say("{0} empires.", stops.length)}
          </p>
          <div className="mt-4 flex flex-wrap gap-3">
            <Link href="/empires/" className={buttonVariants({ variant: "primary", size: "lg" })}>
              {say("Choose a story")}
            </Link>
            <Link href="/" className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "bg-indigo-night/60")}>
              {say("Back to the map")}
            </Link>
          </div>
        </div>
      </li>
    </ol>
  );
});
