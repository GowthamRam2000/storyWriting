"use client";

import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import Link from "next/link";
import { ChevronDown, ChevronLeft, List } from "lucide-react";
import { LampGlyph } from "@/components/icons/Glyphs";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { buttonVariants } from "@/components/ui/button";
import { Sheet } from "@/components/ui/Sheet";
import { EmpirePlate } from "@/components/stories/EmpirePlate";
import { StoryCover } from "@/components/stories/StoryCover";
import type { ArcAction } from "@/components/stories/StoryArc";
import { useReducedMotionPref } from "@/hooks/useReducedMotionPref";
import { emblemInk } from "@/lib/geo";
import { storyCover, type StoryStatus } from "@/lib/stories";
import type { Empire, Story } from "@/types";
import { cn } from "@/lib/utils";

/** How far a painting swings as it leaves, like the side of a turning box. */
const SWING_DEG = 62;

const LAMP = { finished: "lit", reading: "low", unread: "out" } as const;
const SAID = { finished: "finished", reading: "started", unread: "not read yet" } as const;

const overPainting = "grid h-11 place-items-center rounded-full bg-indigo-night/85 text-on-dark shadow-lift transition-[scale] active:scale-95 light:bg-paper";

/**
 * An empire on a phone: every story is a whole screen, and a sideways swipe
 * goes to the next. The paintings are the faces of a box that turns with the
 * thumb; a native scroller drives them, so flicks and screen readers behave.
 */
export function StoryDeck({
  empire,
  facts,
  about,
  stories,
  start,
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
  /** The story to open on. */
  start: number;
  statusOf: (story: Story) => StoryStatus;
  actionOf: (story: Story) => ArcAction;
  onOpen: (event: React.MouseEvent, story: Story, cover: HTMLImageElement | null) => void;
  onNear?: (story: Story) => void;
  /** Stands in for the deck while there are no stories to show. */
  children?: React.ReactNode;
}) {
  const scroller = useRef<HTMLOListElement>(null);
  const still = useReducedMotionPref();
  const [index, setIndex] = useState(start);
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
    setIndex(Math.round(at));
  }, [still]);

  const go = (i: number) => {
    const el = scroller.current;
    el?.scrollTo({ left: i * el.clientWidth, behavior: "instant" });
    turn();
  };

  // Lands on the story to read next, before anything is seen.
  const landed = useRef(false);
  useLayoutEffect(() => {
    const el = scroller.current;
    if (!el || landed.current || !stories.length) return;
    landed.current = true;
    el.scrollLeft = start * el.clientWidth;
    turn();
  }, [start, stories.length, turn]);
  // Paintings mounted by a turn need placing too.
  useLayoutEffect(turn, [index, turn]);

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

  const here = stories[index];
  useEffect(() => {
    if (here) onNear?.(here);
  }, [here?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <section
      aria-labelledby="deck-title"
      className="on-dark relative h-[calc(100svh-var(--dock))] min-h-[32rem] overflow-hidden bg-indigo-night text-on-dark light:bg-[var(--floor)]"
    >
      {stories.length ? (
        <ol
          ref={scroller}
          aria-label={`Stories from the ${empire.name}`}
          className="scrollbar-none absolute inset-0 flex snap-x snap-mandatory overflow-x-auto overflow-y-hidden overscroll-x-contain"
        >
          {stories.map((story, i) => {
            const near = Math.abs(i - index) <= 1;
            const status = statusOf(story);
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
                  onClick={(e) => onOpen(e, story, e.currentTarget.querySelector("img"))}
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
                </Link>
                <div className="pointer-events-none absolute inset-x-0 bottom-0 px-5 pb-5">
                  <h2 className="font-title text-balance text-[clamp(2rem,9.5vw,2.9rem)] leading-[1.04]">{story.title}</h2>
                  <p className="mt-2 line-clamp-3 text-[1.0625rem] leading-relaxed">{story.subtitle || story.summary}</p>
                  <Link
                    href={action.href}
                    tabIndex={i === index ? undefined : -1}
                    onClick={(e) => onOpen(e, story, e.currentTarget.closest("li")?.querySelector("img") ?? null)}
                    className={cn(buttonVariants({ variant: "primary", size: "lg" }), "pointer-events-auto mt-4 w-full")}
                  >
                    <LampGlyph state={LAMP[status]} className="size-6 [&_path[stroke=none]]:fill-madder" />
                    {action.label}
                  </Link>
                </div>
              </li>
            );
          })}
        </ol>
      ) : (
        <div className="absolute inset-0 flex flex-col justify-center px-4 pt-16">{children}</div>
      )}

      <div className="absolute inset-x-0 top-0 z-10 px-3 pt-3">
        <div className="flex items-center justify-between gap-2">
          <Link href="/" aria-label="Back to the journey" className={cn(overPainting, "w-11 shrink-0")}>
            <ChevronLeft className="size-6" aria-hidden />
          </Link>
          <h1 id="deck-title" className="min-w-0">
            <button type="button" onClick={() => setSheet("about")} aria-haspopup="dialog" className={cn(overPainting, "max-w-full grid-flow-col gap-2 pl-3 pr-3 text-[1.0625rem] font-semibold")}>
              <span style={{ color: emblemInk(empire.color) }} aria-hidden>
                <EmpireEmblem id={empire.id} className="size-6" />
              </span>
              <span className="truncate">{empire.name}</span>
              <ChevronDown className="size-5" aria-hidden />
            </button>
          </h1>
          {stories.length ? (
            <button type="button" onClick={() => setSheet("stories")} aria-haspopup="dialog" aria-label={`All ${stories.length} stories`} className={cn(overPainting, "w-11 shrink-0")}>
              <List className="size-6" aria-hidden />
            </button>
          ) : (
            <span className="w-11" aria-hidden />
          )}
        </div>
        {/* One mark for each story: gold once read, long for the one in front. */}
        {stories.length ? (
          <div className="mx-1 mt-3 flex gap-[3px]" aria-hidden>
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
        {here ? `${here.title}, story ${index + 1} of ${stories.length}, ${SAID[statusOf(here)]}` : ""}
      </p>

      <Sheet open={sheet === "stories"} onClose={() => setSheet(null)} title={`${stories.length} stories`}>
        <ol className="-mx-2">
          {stories.map((story, i) => (
            <li key={story.id}>
              <button
                type="button"
                aria-current={i === index ? "true" : undefined}
                onClick={() => {
                  setSheet(null);
                  go(i);
                }}
                className={cn("flex w-full items-start gap-3 rounded-[var(--radius-control)] px-2 py-3 text-left", i === index && "bg-turmeric-soft")}
              >
                <LampGlyph state={LAMP[statusOf(story)]} className="mt-0.5 size-6 shrink-0 text-gold-ink" />
                <span className="min-w-0">
                  <span className="block font-display text-[1.1875rem] font-semibold leading-tight">{story.title}</span>
                  <span className="mt-1 line-clamp-2 block text-[1rem] leading-snug text-ink-soft">{story.subtitle || story.summary}</span>
                  <span className="sr-only">{SAID[statusOf(story)]}</span>
                </span>
              </button>
            </li>
          ))}
        </ol>
      </Sheet>
      <Sheet open={sheet === "about"} onClose={() => setSheet(null)} title={`The real ${empire.name}`}>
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
