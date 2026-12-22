"use client";

import { useRef, useState } from "react";
import Link from "next/link";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { LampGlyph } from "@/components/icons/Glyphs";
import { buttonVariants } from "@/components/ui/button";
import { EmpirePlate } from "@/components/stories/EmpirePlate";
import { StoryCover } from "@/components/stories/StoryCover";
import { storyCover, type StoryStatus } from "@/lib/stories";
import { pluck } from "@/lib/sound";
import type { Story } from "@/types";
import { cn } from "@/lib/utils";

const DRAG_STEP = 90;
/** A quick swipe this long moves one story even if it never reached a full step. */
const FLICK = 28;
/** Covers further from the middle than this are not rendered. */
const REACH = 4;

export interface ArcAction {
  href: string;
  label: string;
}

/**
 * The stories of one empire standing in an arc, like a console's level select.
 * The one in front is large and sharp and carries the only title and button;
 * the lamps below are the index, lit for every story already finished.
 */
export function StoryArc({
  stories,
  index,
  onIndex,
  statusOf,
  actionOf,
  onOpen,
  onNear,
}: {
  stories: Story[];
  index: number;
  onIndex: (index: number) => void;
  statusOf: (story: Story) => StoryStatus;
  actionOf: (story: Story) => ArcAction;
  /** Called with the front cover's image element so it can carry the transition. */
  onOpen: (event: React.MouseEvent, story: Story, cover: HTMLImageElement | null) => void;
  /** The story now in front, to warm its pages. */
  onNear?: (story: Story) => void;
}) {
  const stageRef = useRef<HTMLDivElement>(null);
  const rowRef = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; from: number } | null>(null);
  // Outlives the drag: a phone sends its click some time after the finger lifts.
  const swiped = useRef(false);
  const [failed, setFailed] = useState<Set<string>>(() => new Set());
  const story = stories[index];
  const action = actionOf(story);
  const status = statusOf(story);

  const ring = stories.length > REACH * 2;

  const go = (next: number) => {
    // A full shelf is a ring, so the arc always has neighbours on both sides.
    const target = ring ? (next + stories.length) % stories.length : Math.min(stories.length - 1, Math.max(0, next));
    if (target === index) return;
    pluck(target);
    onIndex(target);
    onNear?.(stories[target]);
  };

  // The covers stay under the finger between steps; written straight to the
  // element so a drag never re-renders.
  const lean = (px: number) => {
    const row = rowRef.current;
    if (!row) return;
    row.style.transition = px ? "none" : "";
    row.style.transform = px ? `translate3d(${px.toFixed(1)}px, 0, 0)` : "";
  };
  const release = () => {
    lean(0);
    drag.current = null;
  };

  const frontCover = () => stageRef.current?.querySelector<HTMLImageElement>("[data-front] img") ?? null;

  const onKeyDown = (e: React.KeyboardEvent) => {
    const step = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (!step) return;
    e.preventDefault();
    go(index + step);
  };

  return (
    <div onKeyDown={onKeyDown} className="[--cover:calc(var(--cover-h)*0.75)] [--cover-h:clamp(14rem,44svh,34rem)] 3xl:[--cover-h:clamp(24rem,49svh,52rem)]">
      <div
        ref={stageRef}
        className="relative h-[calc(var(--cover-h)+1.5rem)] touch-pan-y overflow-x-clip [perspective:1400px]"
        onPointerDown={(e) => {
          swiped.current = false;
          if (e.button === 0) drag.current = { x: e.clientX, from: index };
        }}
        onPointerMove={(e) => {
          const d = drag.current;
          if (!d) return;
          const steps = Math.round((d.x - e.clientX) / DRAG_STEP);
          if (Math.abs(d.x - e.clientX) > 8) swiped.current = true;
          if (steps) go(d.from + steps);
          if (swiped.current) lean((e.clientX - d.x + steps * DRAG_STEP) * 0.7);
        }}
        onPointerUp={(e) => {
          const d = drag.current;
          if (!d) return;
          const swept = d.x - e.clientX;
          if (Math.abs(swept) > FLICK && Math.round(swept / DRAG_STEP) === 0) go(d.from + Math.sign(swept));
          release();
        }}
        onPointerCancel={release}
        onPointerLeave={release}
      >
        <div ref={rowRef} className="absolute inset-0 transition-transform duration-500 ease-page [transform-style:preserve-3d]">
        {stories.map((s, i) => {
          const raw = i - index;
          const half = stories.length / 2;
          const off = ring && Math.abs(raw) > half ? raw - Math.sign(raw) * stories.length : raw;
          if (Math.abs(off) > REACH) return null;
          const front = off === 0;
          const side = Math.sign(off);
          const depth = Math.abs(off);
          const cover = storyCover(s);
          return (
            <Link
              key={s.id}
              href={actionOf(s).href}
              draggable={false}
              data-front={front ? "" : undefined}
              // The titled button below is the way in for keyboards and screen readers.
              tabIndex={-1}
              aria-hidden
              onClick={(e) => {
                if (swiped.current) return e.preventDefault();
                if (front) return onOpen(e, s, frontCover());
                e.preventDefault();
                go(i);
              }}
              className={cn(
                "group absolute left-1/2 top-0 block aspect-[3/4] w-[var(--cover)] cursor-pointer rounded-[var(--radius-card)] transition-[transform,opacity,filter,translate] duration-700 ease-page motion-safe:hover:-translate-y-2",
              )}
              style={{
                transform: front
                  ? "translateX(-50%)"
                  : `translateX(calc(-50% + ${side} * var(--cover) * ${0.46 + depth * 0.46})) translateZ(${-140 - depth * 120}px) rotateY(${side * -48}deg)`,
                opacity: depth === REACH ? 0 : 1,
                filter: front ? undefined : `brightness(calc(1 - ${(0.22 + depth * 0.13).toFixed(2)} * var(--recede)))`,
                zIndex: 10 - depth,
              }}
            >
              <span
                className={cn(
                  "absolute inset-0 overflow-hidden rounded-[inherit] bg-indigo-raised transition-shadow duration-300",
                  // The clear outline makes browsers smooth the edges of a turned card.
                  "outline outline-1 outline-transparent",
                  front
                    ? "shadow-[var(--shadow-book),0_0_0_3px_var(--color-ink)] group-hover:shadow-[var(--shadow-book),0_0_0_4px_var(--color-turmeric)]"
                    : "ring-1 ring-tint/20 group-hover:ring-2 group-hover:ring-turmeric",
                )}
              >
                {cover && !failed.has(s.id) ? null : <EmpirePlate empireId={s.empireId} seed={s.id} />}
                {cover && !failed.has(s.id) ? (
                  <StoryCover
                    src={cover}
                    sizes="(min-width: 1800px) 620px, 410px"
                    onError={() => setFailed((prev) => new Set(prev).add(s.id))}
                    className="object-cover transition-transform duration-700 ease-page group-hover:scale-[1.05]"
                  />
                ) : null}
              </span>
            </Link>
          );
        })}
        </div>
      </div>

      <div className="mx-auto max-w-[46rem] text-center 3xl:max-w-[60rem]">
        <div key={story.id} aria-live="polite" className="motion-safe:animate-[title-rise_500ms_var(--ease-page)_both]">
          <h3 className="font-title text-balance text-[clamp(1.75rem,1.3rem+1.8vw,3.5rem)] leading-[1.05] text-on-dark">{story.title}</h3>
          <p className="mx-auto mt-2 line-clamp-2 max-w-[56ch] text-[1.0625rem] leading-relaxed text-on-dark 3xl:text-[1.25rem]">
            {story.subtitle || story.summary}
          </p>
        </div>
        <div className="mt-4 flex items-center justify-center gap-3">
          <ArcButton label="Previous story" disabled={!ring && index === 0} onClick={() => go(index - 1)}>
            <ChevronLeft className="size-6" aria-hidden />
          </ArcButton>
          <Link
            href={action.href}
            onClick={(e) => onOpen(e, story, frontCover())}
            className={cn(buttonVariants({ variant: "primary", size: "lg" }), "min-w-52")}
          >
            <LampGlyph state={status === "finished" ? "lit" : status === "reading" ? "low" : "out"} className="size-6 [&_path[stroke=none]]:fill-madder" />
            {action.label}
          </Link>
          <ArcButton label="Next story" disabled={!ring && index === stories.length - 1} onClick={() => go(index + 1)}>
            <ChevronRight className="size-6" aria-hidden />
          </ArcButton>
        </div>
      </div>

      <ol className="mx-auto mt-4 flex max-w-full flex-wrap justify-center" aria-label="All stories">
        {stories.map((s, i) => {
          const st = statusOf(s);
          return (
            <li key={s.id}>
              <button
                type="button"
                onClick={() => go(i)}
                aria-current={i === index ? "true" : undefined}
                aria-label={`${s.title}, ${st === "finished" ? "finished" : st === "reading" ? "started" : "not read yet"}`}
                title={s.title}
                className={cn(
                  "grid h-11 w-9 place-items-center rounded-lg transition-[color,translate,scale] duration-200 ease-page sm:w-11",
                  i === index ? "-translate-y-1 scale-125 text-on-dark" : "text-tint/45 hover:-translate-y-1 hover:text-gold-ink",
                )}
              >
                <LampGlyph state={st === "finished" ? "lit" : st === "reading" ? "low" : "out"} className="size-6" />
              </button>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

function ArcButton({ label, children, ...props }: { label: string } & React.ComponentProps<"button">) {
  return (
    <button
      type="button"
      aria-label={label}
      className="grid size-14 shrink-0 place-items-center rounded-full border border-tint/25 bg-indigo-night/60 text-on-dark backdrop-blur-sm light:bg-paper transition-[background-color,border-color,scale] duration-200 ease-page hover:scale-110 hover:border-turmeric hover:bg-indigo-raised active:scale-95 disabled:pointer-events-none disabled:opacity-30"
      {...props}
    >
      {children}
    </button>
  );
}
