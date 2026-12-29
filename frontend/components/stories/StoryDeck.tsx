"use client";

import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { ChevronDown, ChevronLeft, LayoutGrid, Rotate3d } from "lucide-react";
import { BookGlyph } from "@/components/icons/Glyphs";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { buttonVariants } from "@/components/ui/button";
import { Sheet } from "@/components/ui/Sheet";
import { EmpirePlate } from "@/components/stories/EmpirePlate";
import { StoryCover } from "@/components/stories/StoryCover";
import { PaintedCard } from "@/components/stories/PaintedCard";
import { CityInHand } from "@/components/world/CityInHand";
import { LivePainting } from "@/components/fx/LivePainting";
import type { ArcAction } from "@/components/stories/StoryArc";
import { useReducedMotionPref } from "@/hooks/useReducedMotionPref";
import { tallArt } from "@/lib/empires";
import { emblemInk, SEATS } from "@/lib/geo";
import { useReaderStore } from "@/stores/readerStore";
import { storyCover, type StoryStatus } from "@/lib/stories";
import type { Empire, Story } from "@/types";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

/** How far a painting swings as it leaves, like the side of a turning box. */
const SWING_DEG = 62;

/** The story last opened in each empire, so that leaving it returns to its painting. */
const leftFrom = new Map<string, string>();

const SAID = { finished: "finished", reading: "started", unread: "not read yet" } as const;

const overPainting = "grid h-11 place-items-center rounded-full bg-indigo-night/85 text-on-dark shadow-lift transition-[scale] active:scale-95 light:bg-paper";

/**
 * An empire on a phone. First its capital, which builds itself while the
 * stories are fetched and can be turned in the hand; then every story, each a
 * whole screen, a sideways swipe apart. They are the faces of a box that turns
 * with the thumb; a native scroller drives them, so flicks and screen readers
 * behave.
 */
export function StoryDeck({
  empire,
  facts,
  about,
  stories,
  active,
  next,
  statusOf,
  actionOf,
  onOpen,
  onNear,
  children,
}: {
  empire: Empire;
  /** When and where, in one line. */
  facts: string;
  about: string[];
  stories: Story[];
  /** False on wider screens, where nothing here is seen. */
  active: boolean;
  /** The story to read next. */
  next: number;
  statusOf: (story: Story) => StoryStatus;
  actionOf: (story: Story) => ArcAction;
  onOpen: (event: React.MouseEvent, story: Story, cover: HTMLImageElement | null) => void;
  onNear?: (story: Story) => void;
  /** Stands in for the deck while there are no stories to show. */
  children?: React.ReactNode;
}) {
  const say = useSay();
  const scroller = useRef<HTMLOListElement>(null);
  const still = useReducedMotionPref();
  const keepStill = useReaderStore((s) => s.still);
  /** Which face is in front: 0 is the capital, then the stories. */
  const [face, setFace] = useState(0);
  const index = face - 1;
  const [city, setCity] = useState<"building" | "live" | "failed">("building");
  const [turned, setTurned] = useState(false);
  const [failed, setFailed] = useState<Set<string>>(() => new Set());
  const [sheet, setSheet] = useState<"stories" | "about" | null>(null);

  const turn = useCallback(() => {
    const el = scroller.current;
    if (!el?.clientWidth) return;
    const at = el.scrollLeft / el.clientWidth;
    el.querySelectorAll<HTMLElement>(":scope > li").forEach((li, i) => {
      const away = Math.max(-1, Math.min(1, i - at));
      const art = li.firstElementChild as HTMLElement | null;
      const words = li.lastElementChild as HTMLElement | null;
      if (!art || !words) return;
      if (!still) {
        // Both faces hinge on the edge they share.
        art.style.transformOrigin = away > 0 ? "0% 50%" : "100% 50%";
        art.style.transform = away ? `perspective(60rem) rotateY(${(away * SWING_DEG).toFixed(2)}deg)` : "";
      }
      words.style.opacity = String(Math.max(0, 1 - Math.abs(away) * 2.4));
    });
    setFace(Math.round(at));
  }, [still]);

  const go = (i: number, behavior: ScrollBehavior = "instant") => {
    const el = scroller.current;
    el?.scrollTo({ left: (i + 1) * el.clientWidth, behavior: still ? "instant" : behavior });
    turn();
  };

  // Coming back from a story still to be finished lands on it; everybody else arrives at the capital.
  const landed = useRef(false);
  useLayoutEffect(() => {
    const el = scroller.current;
    if (!el || landed.current || !stories.length) return;
    landed.current = true;
    const from = stories.findIndex((s) => s.id === leftFrom.get(empire.id));
    if (from < 0 || statusOf(stories[from]) === "finished") return;
    el.scrollLeft = (from + 1) * el.clientWidth;
    turn();
  }, [stories, statusOf, empire.id, turn]);
  // Paintings mounted by a turn need placing too.
  useLayoutEffect(turn, [face, turn]);

  useEffect(() => {
    const el = scroller.current;
    if (!el) return;
    let raf = 0;
    const onScroll = () => {
      raf ||= requestAnimationFrame(() => {
        raf = 0;
        turn();
      });
    };
    el.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      cancelAnimationFrame(raf);
      el.removeEventListener("scroll", onScroll);
    };
  }, [turn, stories.length]);

  const here: Story | undefined = stories[index];
  const upNext: Story | undefined = stories[next];
  const done = useMemo(() => stories.filter((s) => statusOf(s) === "finished").length, [stories, statusOf]);
  const place = SEATS[empire.id]?.place ?? empire.name;
  const open = (event: React.MouseEvent, story: Story, cover: HTMLImageElement | null) => {
    leftFrom.set(empire.id, story.id);
    onOpen(event, story, cover);
  };
  useEffect(() => {
    if (here) onNear?.(here);
  }, [here?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <section
      aria-labelledby="deck-title"
      className="deck on-dark relative h-[calc(100svh-var(--dock))] min-h-[32rem] overflow-hidden bg-indigo-night text-on-dark light:bg-[var(--floor)]"
    >
      {(
        <ol
          ref={scroller}
          aria-label={say("Stories from the {0}", empire.name)}
          className="scrollbar-none absolute inset-0 flex snap-x snap-mandatory overflow-x-auto overflow-y-hidden overscroll-x-contain"
        >
          <li className="relative h-full w-full shrink-0 snap-center snap-always" aria-hidden={face !== 0 || undefined}>
            <div className="over-art absolute inset-0 overflow-hidden bg-indigo-night" onPointerMove={() => setTurned(true)}>
              {active && empire.imageUrl && city !== "live" ? (
                <Image
                  src={tallArt(empire.imageUrl)}
                  alt=""
                  fill
                  unoptimized
                  className={cn("object-cover object-[50%_25%] transition-[filter,opacity] duration-1000", city === "building" && "opacity-35 blur-[14px]")}
                />
              ) : null}
              {active && city !== "failed" ? (
                <CityInHand
                  id={empire.id}
                  color={empire.color}
                  still={still || keepStill}
                  shown={face === 0 && sheet === null}
                  onReady={() => setCity("live")}
                  onFail={() => setCity("failed")}
                  className={cn("absolute inset-0 transition-opacity duration-500", city !== "live" && "opacity-0")}
                />
              ) : null}
              <div className="pointer-events-none absolute inset-x-0 bottom-0 h-[52%] bg-[linear-gradient(0deg,rgb(var(--shade)/0.96)_34%,rgb(var(--shade)/0.6)_66%,transparent)]" aria-hidden />
            </div>
            <div className="over-art absolute inset-x-0 bottom-0 px-5 pb-5">
              {city === "live" && !turned && !still ? (
                <p className="pointer-events-none mb-5 flex items-center justify-center gap-2 text-[1rem] font-semibold motion-safe:animate-[title-rise_700ms_var(--ease-page)_3200ms_both]">
                  <Rotate3d className="size-5 text-gold-ink" aria-hidden />
                  {say("Turn it with your thumb")}
                </p>
              ) : null}
              <h2 className={cn("font-title text-balance leading-none [text-shadow:0_2px_24px_rgb(7_10_31/0.7)]", say(place).length > 12 ? "text-[clamp(2rem,10vw,3rem)]" : "text-[clamp(2.75rem,14vw,4rem)]")}>{say(place)}</h2>
              <p className="mt-2.5 text-[1.0625rem] leading-snug text-ink-soft">{facts}</p>
              {stories.length ? (
                <>
                  <p className="mt-2 text-[1.0625rem] font-semibold leading-snug">
                    {done === 0
                      ? say("{0} {1} to read here.", stories.length, stories.length === 1 ? "story" : "stories")
                      : done === stories.length
                        ? say("You have finished every story here.")
                        : say("{0} of {1} stories finished.", done, stories.length)}
                  </p>
                  {upNext && statusOf(upNext) === "reading" ? (
                    <Link
                      href={actionOf(upNext).href}
                      tabIndex={face === 0 ? undefined : -1}
                      onClick={(e) => open(e, upNext, null)}
                      className={cn(buttonVariants({ variant: "primary", size: "lg" }), "mt-4 h-auto min-h-14 w-full whitespace-normal py-3")}
                    >
                      <BookGlyph className="size-6 shrink-0" />
                      {say("Continue {0}", upNext.title)}
                    </Link>
                  ) : (
                    <button
                      type="button"
                      tabIndex={face === 0 ? undefined : -1}
                      onClick={() => go(next, "smooth")}
                      className={cn(buttonVariants({ variant: "primary", size: "lg" }), "mt-4 w-full")}
                    >
                      <BookGlyph className="size-6" />
                      {done === 0 || done === stories.length ? say("Choose a story") : say("Choose the next story")}
                    </button>
                  )}
                </>
              ) : (
                <div className="mt-2 [&_.py-24]:py-6">{children}</div>
              )}
            </div>
          </li>
          {stories.map((story, i) => {
            const near = Math.abs(i - index) <= 1;
            const action = actionOf(story);
            const cover = storyCover(story);
            const picture = cover && !failed.has(story.id);
            return (
              <li key={story.id} className="relative h-full w-full shrink-0 snap-center snap-always" aria-hidden={i !== index || undefined}>
                <Link
                  href={action.href}
                  tabIndex={-1}
                  aria-hidden
                  draggable={false}
                  onClick={(e) => open(e, story, e.currentTarget.querySelector("img"))}
                  className="deck-art absolute inset-x-0 top-0 block"
                >
                  {near && !picture ? <EmpirePlate empireId={story.empireId} seed={story.id} /> : null}
                  {near && picture ? (
                    <StoryCover
                      src={cover}
                      sizes="100vw"
                      onError={() => setFailed((prev) => new Set(prev).add(story.id))}
                      className="object-cover object-[50%_25%]"
                    />
                  ) : null}
                  {near && picture && !still && !keepStill ? <LivePainting src={cover} awake={i === index && sheet === null} /> : null}
                </Link>
                <div className="pointer-events-none absolute inset-x-0 bottom-0 px-5 pb-5">
                  <h2 className="font-title text-balance text-[clamp(2rem,9.5vw,2.9rem)] leading-[1.04]">{story.title}</h2>
                  <p className="mt-2 line-clamp-3 text-[1.0625rem] leading-relaxed">{story.subtitle || story.summary}</p>
                  <Link
                    href={action.href}
                    tabIndex={i === index ? undefined : -1}
                    onClick={(e) => open(e, story, e.currentTarget.closest("li")?.querySelector("img") ?? null)}
                    className={cn(buttonVariants({ variant: "primary", size: "lg" }), "pointer-events-auto mt-4 w-full")}
                  >
                    <BookGlyph className="size-6" />
                    {action.label}
                  </Link>
                </div>
              </li>
            );
          })}
        </ol>
      )}

      <div className="absolute inset-x-0 top-0 z-10 px-3 pt-3">
        <div className="flex items-center justify-between gap-2">
          <Link href="/" aria-label={say("Back to the journey")} className={cn(overPainting, "w-11 shrink-0")}>
            <ChevronLeft className="size-6" aria-hidden />
          </Link>
          <h1 id="deck-title" className="min-w-0">
            <button type="button" onClick={() => setSheet("about")} aria-haspopup="dialog" className={cn(overPainting, "max-w-full grid-flow-col gap-2 pl-3 pr-3 text-[1.0625rem] font-semibold")}>
              <span style={{ color: emblemInk(empire.color) }} aria-hidden>
                <EmpireEmblem id={empire.id} className="size-6" />
              </span>
              <span className="truncate">{say(empire.name)}</span>
              <ChevronDown className="size-5" aria-hidden />
            </button>
          </h1>
          {stories.length ? (
            <button type="button" onClick={() => setSheet("stories")} aria-haspopup="dialog" aria-label={say("All {0} stories", stories.length)} className={cn(overPainting, "w-11 shrink-0")}>
              <LayoutGrid className="size-5" aria-hidden />
            </button>
          ) : (
            <span className="w-11" aria-hidden />
          )}
        </div>
        {/* One mark for each story: gold once read, long for the one in front. The capital counts them in words instead. */}
        {stories.length ? (
          <div className={cn("mx-1 mt-3 flex gap-[3px] transition-opacity duration-300", face === 0 && "opacity-0")} aria-hidden>
            {stories.map((story, i) => (
              <span
                key={story.id}
                className={cn(
                  "h-1 rounded-full shadow-[0_0_0_1px_rgb(7_10_31/0.35)] transition-[flex-grow,background-color] duration-300 ease-page",
                  i === index ? "grow-[4]" : "grow",
                  statusOf(story) === "finished" ? "bg-turmeric" : i === index ? "bg-white" : "bg-white/60",
                )}
              />
            ))}
          </div>
        ) : null}
      </div>
      <p className="sr-only" aria-live="polite">
        {here ? say("{0}, story {1} of {2}, {3}", here.title, index + 1, stories.length, SAID[statusOf(here)]) : ""}
      </p>

      <Sheet open={sheet === "stories"} onClose={() => setSheet(null)} title={say("{0} stories", stories.length)}>
        <p className="text-[1.0625rem] leading-snug text-ink-soft">{say("A painting gets its colours back when you finish its story.")}</p>
        <ol className="mt-4 grid grid-cols-2 gap-x-3 gap-y-5">
          {stories.map((story, i) => (
            <li key={story.id}>
              <button
                type="button"
                aria-current={i === index ? "true" : undefined}
                onClick={() => {
                  setSheet(null);
                  go(i);
                }}
                className="block w-full rounded-[var(--radius-control)] text-left transition-[scale] active:scale-[0.97]"
              >
                <PaintedCard story={story} status={statusOf(story)} />
                <span className="mt-2 block font-display text-[1.125rem] font-semibold leading-tight">{story.title}</span>
                <span className="sr-only">, {say(SAID[statusOf(story)])}</span>
              </button>
            </li>
          ))}
        </ol>
      </Sheet>
      <Sheet open={sheet === "about"} onClose={() => setSheet(null)} title={say("The real {0}", empire.name)}>
        <p className="font-semibold leading-snug text-ink-soft">{facts}</p>
        <div className="mt-4 space-y-4 text-[1.125rem] leading-[1.7]">
          {about.map((p, i) => (
            <p key={i}>{p}</p>
          ))}
        </div>
      </Sheet>
    </section>
  );
}
