"use client";

import { useEffect, useState } from "react";
import { useIsPresent } from "framer-motion";
import { LivingPainting } from "@/components/reader/LivingPainting";
import { StoryArt } from "@/components/reader/Stage";
import { canOptimiseImage, coverFile } from "@/lib/stories";
import { useThemeStore } from "@/stores/themeStore";
import { cn } from "@/lib/utils";

/** How long a reader is left without a picture while the living one gets ready. */
const PATIENCE_MS = 1400;

/** What to show for a painting: a copy WebGL may read, and the shapes in front of it. */
function sourcesFor(src: string): { art: string; front: string | null; readable: boolean } {
  const cover = coverFile(src);
  if (cover) return { art: `${cover}-960.webp`, front: `${cover}-front.webp`, readable: true };
  const empire = src.match(/^(\/images\/capitals\/[\w-]+)\.jpg$/);
  if (empire) return { art: src, front: `${empire[1]}-front.webp`, readable: true };
  return { art: src, front: null, readable: canOptimiseImage(src) };
}

/**
 * The picture side of a story's title card. The whole painting stands beside
 * the words (above them on a phone) and melts into the dark at night; by day
 * its edge is cut clean. See .title-art in globals.css for the shapes.
 */
export function TitleStage({
  src,
  alt,
  color,
  still,
  play,
  quick,
  carried,
  hurry,
  onError,
}: {
  src: string;
  alt: string;
  color?: string;
  /** No movement of any kind. */
  still: boolean;
  play: boolean;
  quick: boolean;
  /** The picture flew in from the last screen, so it is already painted. */
  carried: boolean;
  hurry: boolean;
  onError: () => void;
}) {
  const day = useThemeStore((s) => s.theme === "light");
  const present = useIsPresent();
  const { art, front, readable } = sourcesFor(src);
  const [copyFailed, setCopyFailed] = useState(false);
  const shown = copyFailed ? src : art;
  const moves = !still && readable && !copyFailed;
  const [state, setState] = useState<"waiting" | "live" | "plain">(moves ? "waiting" : "plain");
  const [wide, setWide] = useState(src.startsWith("/images/capitals/"));

  useEffect(() => {
    if (state !== "waiting") return;
    const timer = setTimeout(() => setState((s) => (s === "waiting" ? "plain" : s)), PATIENCE_MS);
    return () => clearTimeout(timer);
  }, [state]);

  const pose = "object-cover object-[50%_25%]";
  return (
    <div className="absolute inset-0 overflow-hidden">
      {/* The room the painting hangs in: its own colours, far out of focus. */}
      {/* eslint-disable-next-line @next/next/no-img-element -- the same file as the painting, already small */}
      <img src={shown} alt="" className="absolute -inset-[10%] size-[120%] max-w-none object-cover opacity-30 blur-[60px] light:hidden" />
      <div className="absolute inset-0 bg-[radial-gradient(90%_90%_at_75%_40%,transparent,rgb(var(--shade)/0.75))] light:hidden" aria-hidden />
      <div className="title-art" data-wide={wide || undefined} data-travel-plate>
        <StoryArt
          key={`copy-${shown}`}
          src={shown}
          alt={alt}
          sizes="(min-width: 48rem) 56vw, 100vw"
          priority
          onError={() => (shown === src ? onError() : setCopyFailed(true))}
          onSize={(w, h) => setWide(w > h)}
          className={cn(pose, "transition-opacity duration-700", state === "waiting" && "opacity-0")}
        />
        {moves ? (
          <LivingPainting
            key={`living-${art}`}
            src={art}
            front={front}
            color={color}
            day={day}
            play={play}
            quick={quick}
            carried={carried}
            late={state === "plain"}
            hurry={hurry}
            leaving={!present}
            onReady={(live) => setState(live ? "live" : "plain")}
            className={cn("transition-opacity duration-700", state !== "live" && "opacity-0")}
          />
        ) : null}
      </div>
      {/* Under the toolbar. */}
      <div className="absolute inset-x-0 top-0 h-24 bg-[linear-gradient(180deg,rgb(var(--shade)/0.6),transparent)] light:hidden" aria-hidden />
    </div>
  );
}
