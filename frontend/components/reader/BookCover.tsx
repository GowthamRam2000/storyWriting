"use client";

import { useEffect, useLayoutEffect, useRef, useState } from "react";
import type { Story } from "@/types";
import { BoardOrnament } from "@/components/reader/PageOrnament";
import { EmpirePlate } from "@/components/stories/EmpirePlate";
import { StoryCover } from "@/components/stories/StoryCover";
import { storyCover } from "@/lib/stories";
import { lightOf } from "@/lib/geo";
import { cn } from "@/lib/utils";

const SWING_MS = 1150;
/** The shut book is seen for a moment before it opens, and after it closes. */
const REST_MS = 380;
/** The boards stand a little proud of the paper. */
const LIP = 7;

/**
 * One board of the book, hinged at the spine. The front opens from the right
 * page to the left; the back closes the other way over the last page. A shut
 * book is one page wide, so the whole book slides to stay in the middle.
 */
export function BookCover({
  board,
  opening,
  waiting,
  half,
  height,
  story,
  color,
  onDone,
}: {
  board: "front" | "back";
  /** Swinging open, rather than shut. */
  opening: boolean;
  /** Held shut while the picture from the last screen is still landing on it. */
  waiting: boolean;
  half: number;
  height: number;
  story: Story;
  color?: string;
  onDone: () => void;
}) {
  const hinge = useRef<HTMLDivElement>(null);
  const lining = useRef<HTMLDivElement>(null);
  const shade = useRef<HTMLDivElement>(null);
  const done = useRef(onDone);
  useEffect(() => {
    done.current = onDone;
  });
  const front = board === "front";
  const way = front ? -1 : 1;

  useLayoutEffect(() => {
    // The book itself: moved as a whole, with its uncovered half hidden while it is shut.
    const book = hinge.current?.closest<HTMLElement>("[data-book]");
    const pages = book?.querySelector<HTMLElement>("[data-prose-view]");
    const edge = book?.querySelector<HTMLElement>(`[data-block=${front ? "left" : "right"}]`);
    if (!book || !pages) return;

    /** 1 is shut, 0 lies open. */
    const draw = (shut: number) => {
      const angle = 180 * (1 - shut);
      const bare = angle < 90;
      book.style.transform = `translateX(${((way * half) / 2) * shut}px)`;
      pages.style.clipPath = bare ? `inset(-60px ${front ? "-60px" : "50%"} -60px ${front ? "50%" : "-60px"})` : "";
      if (edge) edge.style.visibility = bare ? "hidden" : "";
      if (hinge.current) hinge.current.style.transform = `rotateY(${way * angle}deg)`;
      // The lining gives way to the page it has come to rest on.
      if (lining.current) lining.current.style.opacity = String(Math.min(1, shut / 0.1));
      if (shade.current) shade.current.style.opacity = String(0.55 * Math.sin((angle * Math.PI) / 180));
    };

    draw(opening ? 1 : 0);
    let raf = 0;
    let rest: ReturnType<typeof setTimeout> | undefined;
    const swing = () => {
      let start = 0;
      const frame = (now: number) => {
        start ||= now;
        const p = Math.min(1, (now - start) / SWING_MS);
        const eased = p < 0.5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2;
        draw(opening ? 1 - eased : eased);
        if (p < 1) raf = requestAnimationFrame(frame);
        else if (opening) done.current();
        else rest = setTimeout(() => done.current(), REST_MS);
      };
      raf = requestAnimationFrame(frame);
    };
    if (opening) {
      if (!waiting) rest = setTimeout(swing, REST_MS);
    } else swing();

    return () => {
      cancelAnimationFrame(raf);
      clearTimeout(rest);
      book.style.transform = "";
      pages.style.clipPath = "";
      if (edge) edge.style.visibility = "";
    };
  }, [front, way, opening, waiting, half]);

  const [w, h] = [half + LIP, height + LIP * 2];
  const cloth = { background: `radial-gradient(120% 90% at 30% 10%, rgb(255 255 255 / 0.14), transparent 60%), color-mix(in oklab, ${color ?? "#4a3a7a"} 52%, #0b0f2b)` };
  const face = "absolute inset-0 overflow-hidden rounded-[8px] [backface-visibility:hidden]";
  const art = storyCover(story);
  const [noArt, setNoArt] = useState(false);

  return (
    <div
      aria-hidden
      inert
      className="pointer-events-none absolute z-30"
      style={{ top: -LIP, left: front ? half : -LIP, width: w, height: h, perspective: 2600, perspectiveOrigin: front ? "0% 50%" : "100% 50%" }}
    >
      <div ref={hinge} className={cn("absolute inset-0 [transform-style:preserve-3d]", front ? "origin-left" : "origin-right")}>
        <div className={cn(face, "text-[#FFD27A] shadow-[0_24px_60px_-20px_rgb(0_0_0/0.7)]")} style={cloth}>
          <BoardOrnament empireId={story.empireId} width={w} height={h} />
          <div className="absolute inset-[5.25rem] flex flex-col items-center justify-center gap-[4%] text-center">
            <div
              className="relative aspect-[3/4] h-[68%] overflow-hidden rounded-b-lg rounded-t-[999px] shadow-[0_0_0_3px_#FFD27A,0_0_0_9px_rgb(7_10_31/0.35)]"
              data-travel-plate={front && opening ? "" : undefined}
            >
              {front && art && !noArt ? (
                <StoryCover src={art} sizes="30vw" className="object-cover object-[50%_25%]" onError={() => setNoArt(true)} />
              ) : (
                <EmpirePlate empireId={story.empireId} seed={front ? story.id : undefined} />
              )}
            </div>
            {front ? (
              <p className="font-title line-clamp-2 max-w-full text-[clamp(1.5rem,2.4vw,2.75rem)] leading-tight text-[#FFF6E5]">{story.title}</p>
            ) : null}
          </div>
          {/* The groove along the hinge. */}
          <span className={cn("absolute inset-y-0 w-5 bg-[linear-gradient(90deg,rgb(0_0_0/0.45),rgb(255_255_255/0.12)_60%,transparent)]", front ? "left-0" : "right-0 -scale-x-100")} />
        </div>
        <div ref={lining} className={cn(face, "[transform:rotateY(180deg)]")} style={{ backgroundColor: `color-mix(in oklab, ${lightOf(color)} 38%, #FFF6E5)` }}>
          <div className="absolute inset-0 text-[#1A2150]/45">
            <BoardOrnament empireId={story.empireId} width={w} height={h} />
          </div>
          <div ref={shade} className="absolute inset-0 bg-[#0a0a24]" />
        </div>
      </div>
    </div>
  );
}
