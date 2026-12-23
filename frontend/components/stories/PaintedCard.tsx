"use client";

import { useEffect, useRef, useState } from "react";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { LampGlyph } from "@/components/icons/Glyphs";
import { EmpirePlate } from "@/components/stories/EmpirePlate";
import { StoryCover } from "@/components/stories/StoryCover";
import { storyCover, type StoryStatus } from "@/lib/stories";
import { tiltState, watchTilt } from "@/lib/tilt";
import type { Story } from "@/types";
import { cn } from "@/lib/utils";

const LAMP = { finished: "lit", reading: "low", unread: "out" } as const;

/**
 * A story as a painted card. Until the story is finished it is only an ink
 * drawing; finishing it gives the colours and the gold edge.
 */
export function PaintedCard({ story, status, sizes = "50vw", className }: { story: Story; status: StoryStatus; sizes?: string; className?: string }) {
  const cover = storyCover(story);
  const [failed, setFailed] = useState(false);
  const won = status === "finished";
  return (
    <span className={cn("painted-card relative block aspect-[3/4] overflow-hidden rounded-[0.9rem] bg-indigo-night", won && "painted-card--won", className)}>
      <span className={cn("absolute inset-0", !won && "grayscale-[0.94] brightness-[0.62] contrast-[1.08]")}>
        {cover && !failed ? (
          <StoryCover src={cover} sizes={sizes} onError={() => setFailed(true)} className="object-cover object-[50%_25%]" />
        ) : (
          <EmpirePlate empireId={story.empireId} seed={story.id} />
        )}
      </span>
      <span className="over-art absolute bottom-2 right-2 grid size-9 place-items-center rounded-full bg-indigo-night/85" aria-hidden>
        <LampGlyph state={LAMP[status]} className={cn("size-6", won ? "text-gold-ink" : "text-ink-soft")} />
      </span>
    </span>
  );
}

/**
 * The card just won, held up to the light: it turns over once, then leans with
 * the phone or the finger, and the gilding catches the light as it does.
 */
export function WonCard({ story, still, className }: { story: Story; still: boolean; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const lean = (x: number, y: number) => {
    const el = ref.current;
    if (!el) return;
    el.style.setProperty("--rx", `${(-y * 14).toFixed(2)}deg`);
    el.style.setProperty("--ry", `${(x * 18).toFixed(2)}deg`);
    el.style.setProperty("--sheen", `${(Math.abs(x) < 0.02 ? 100 : 50 - x * 50).toFixed(1)}%`);
  };
  useEffect(() => {
    if (still || tiltState() !== "free") return;
    return watchTilt((l) => lean(l.x, -l.y));
  }, [still]);
  return (
    <div
      ref={ref}
      className={cn("won-card touch-none", className)}
      onPointerMove={(e) => {
        if (still) return;
        const box = e.currentTarget.getBoundingClientRect();
        lean(((e.clientX - box.left) / box.width) * 2 - 1, 1 - ((e.clientY - box.top) / box.height) * 2);
      }}
      onPointerUp={() => lean(0, 0)}
      onPointerCancel={() => lean(0, 0)}
      onPointerLeave={() => lean(0, 0)}
    >
      <div className="won-card__leaf">
        <div className="won-card__face">
          <PaintedCard story={story} status="finished" sizes="60vw" className="size-full" />
          <span className="won-card__sheen" aria-hidden />
        </div>
        <div className="won-card__back over-art grid place-items-center bg-indigo text-gold-ink" aria-hidden>
          <EmpireEmblem id={story.empireId} className="size-20" />
        </div>
      </div>
    </div>
  );
}
