"use client";

import { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { useTilt } from "@/components/fx/useTilt";
import { Clock, Layers, Play } from "lucide-react";
import type { Story } from "@/types";
import { ERA_BANDS, ERA_CLASSES, type EraBand } from "@/lib/empires";
import { pageTotal, storyCover, canOptimiseImage } from "@/lib/stories";
import { cn } from "@/lib/utils";

/**
 * Story art through next/image (the backend serves ~3 MB PNGs, so resizing is
 * not optional), falling back to the title's initial when there is no cover or
 * it fails to load.
 */
export function StoryArt({
  src,
  title,
  sizes,
  className,
  priority = false,
}: {
  src: string | null;
  title?: string;
  sizes: string;
  className?: string;
  priority?: boolean;
}) {
  const [broken, setBroken] = useState(false);
  if (!src || broken) {
    return (
      <span className="absolute inset-0 flex items-center justify-center bg-palm-soft font-display text-7xl font-bold text-palm" aria-hidden>
        {title?.[0]?.toUpperCase()}
      </span>
    );
  }
  return (
    <Image
      src={src}
      alt=""
      fill
      sizes={sizes}
      priority={priority}
      unoptimized={!canOptimiseImage(src)}
      onError={() => setBroken(true)}
      className={cn("object-cover", className)}
    />
  );
}

/**
 * A story as key art on the home page: its first illustration fills the tile,
 * the title sits over a floor scrim. Links to the empire's shelf, since
 * signed-out readers can't open the reader directly.
 */
export function FeaturedStory({
  story,
  empireName,
  empireId,
  band,
  large = false,
  sizes,
  className,
}: {
  story: Story;
  empireName: string;
  empireId: string;
  band: EraBand | null;
  large?: boolean;
  sizes: string;
  className?: string;
}) {
  const tilt = useTilt<HTMLAnchorElement>();
  const cover = storyCover(story);
  const pages = pageTotal(story);
  const era = band ? ERA_BANDS.find((b) => b.id === band) : null;

  return (
    <Link
      href={`/empires/${empireId}/`}
      {...tilt}
      className={cn(
        "group relative isolate flex flex-col justify-end overflow-hidden rounded-[var(--radius-card)] bg-indigo-raised ring-1 ring-white/10 transition-[box-shadow,transform] duration-300 ease-page hover:shadow-select focus-visible:shadow-select focus-visible:outline-none",
        className,
      )}
    >
      <span className="absolute inset-0 -z-10 overflow-hidden" aria-hidden>
        <StoryArt
          src={cover}
          title={story.title}
          sizes={sizes}
          className="transition-transform duration-700 ease-page group-hover:scale-[1.04] group-focus-visible:scale-[1.04]"
        />
        <span className="absolute inset-0 bg-[linear-gradient(180deg,rgba(6,6,8,0.35)_0%,transparent_20%,rgba(6,6,8,0.55)_42%,rgba(6,6,8,0.88)_64%,rgba(6,6,8,0.97)_100%)] max-sm:bg-[linear-gradient(180deg,rgba(6,6,8,0.35)_0%,transparent_16%,rgba(6,6,8,0.8)_36%,rgba(6,6,8,0.97)_70%)]" />
      </span>

      {era && band ? (
        <span
          className={cn(
            "absolute left-4 top-4 inline-flex items-center gap-2 rounded-full border border-white/15 bg-indigo-night/60 px-3 py-1.5 text-sm font-semibold backdrop-blur-sm sm:left-5 sm:top-5",
            ERA_CLASSES[band].text,
          )}
        >
          <span className={cn("size-2 rounded-full", ERA_CLASSES[band].dot)} aria-hidden />
          {era.label}
        </span>
      ) : null}

      <span
        className="absolute right-4 top-4 grid size-11 place-items-center rounded-full bg-turmeric text-on-gold opacity-0 shadow-lift transition-[opacity,transform] duration-300 ease-page group-hover:opacity-100 group-focus-visible:opacity-100 motion-safe:translate-y-1 motion-safe:group-hover:translate-y-0 sm:right-5 sm:top-5"
        aria-hidden
      >
        <Play className="size-4 fill-current" />
      </span>

      <span className={cn("relative block p-5 sm:p-6", large && "lg:p-9 3xl:p-12")}>
        <span className="hud-label block truncate text-on-dark-soft">{empireName}</span>
        <h3
          className={cn(
            "mt-2 text-balance font-display font-bold leading-[1.05] tracking-[-0.015em] text-on-dark",
            large
              ? "text-[1.75rem] sm:text-[2.25rem] lg:text-[2.75rem] 3xl:text-[3.5rem]"
              : "text-[1.5rem] sm:text-[1.75rem] 3xl:text-[2rem]",
          )}
        >
          {story.title}
        </h3>
        {large && story.summary ? (
          <span className="mt-3 line-clamp-2 max-w-[60ch] text-[1.0625rem] leading-relaxed text-on-dark/85 max-sm:hidden 3xl:text-[1.1875rem]">
            {story.summary}
          </span>
        ) : null}
        <span className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-[0.95rem] text-on-dark-soft">
          {story.estimatedReadTimeMin ? (
            <span className="inline-flex items-center gap-1.5">
              <Clock className="size-4" aria-hidden />
              {story.estimatedReadTimeMin} min read
            </span>
          ) : null}
          {pages ? (
            <span className="inline-flex items-center gap-1.5">
              <Layers className="size-4" aria-hidden />
              {pages} illustrated pages
            </span>
          ) : null}
        </span>
      </span>
    </Link>
  );
}
