"use client";

import { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { useTilt } from "@/components/fx/useTilt";
import { Check, Clock, Lock } from "lucide-react";
import type { Story } from "@/types";
import { pageTotal, storyCover, type StoryStatus, canOptimiseImage } from "@/lib/stories";

/** Default `sizes` for the empire page's chapter grid (1 → 2 → 3 → 4 → 5 columns). */
const GRID_SIZES =
  "(min-width: 2400px) 19vw, (min-width: 1536px) 23vw, (min-width: 1024px) 30vw, (min-width: 640px) 46vw, 100vw";

/**
 * A chapter tile: the story's first illustration as 16:10 key art, its
 * chapter number, title in Eczar, and where the reader is in it. Hover and
 * keyboard focus get the gold select halo.
 */
export function StoryCard({
  story,
  href,
  status,
  page,
  total,
  locked = false,
  showStatus = true,
  onPrefetch,
  chapter,
  sizes = GRID_SIZES,
}: {
  story: Story;
  href: string;
  status: StoryStatus;
  /** Current page (1-based) when status is "reading". */
  page?: number;
  total?: number;
  /** Signed out: the card leads to sign-in instead of the reader. */
  locked?: boolean;
  /** False until client state hydrates, so SSR and first paint agree. */
  showStatus?: boolean;
  /** Speculative story prefetch on hover/focus so opening the reader is instant. */
  onPrefetch?: () => void;
  /** 1-based position in the empire's full list, so filtering never renumbers. */
  chapter?: number;
  /** `sizes` for the cover; override when the tile sits in a different grid. */
  sizes?: string;
}) {
  const tilt = useTilt<HTMLAnchorElement>();
  const cover = storyCover(story);
  const [failedSrc, setFailedSrc] = useState<string | null>(null);
  const showCover = Boolean(cover) && failedSrc !== cover;
  const pages = total || pageTotal(story);
  const reading = showStatus && status === "reading";
  const finished = showStatus && status === "finished";
  const current = Math.max(1, page || 1);
  const percent = pages > 0 && page ? Math.min(100, Math.round((page / pages) * 100)) : 0;
  const blurb = story.subtitle || story.summary;

  return (
    <Link
      href={href}
      onMouseEnter={onPrefetch}
      onFocus={onPrefetch}
      {...tilt}
      className="group relative flex h-full flex-col overflow-hidden rounded-[var(--radius-card)] border border-line bg-paper outline-offset-4 transition-[box-shadow,border-color,transform] duration-300 ease-page hover:border-transparent hover:shadow-select focus-visible:border-transparent focus-visible:shadow-select motion-safe:hover:-translate-y-1"
    >
      <div className="relative aspect-[16/10] overflow-hidden bg-palm-soft">
        {/* The letter sits underneath, so a slow or failed cover never leaves a blank tile. */}
        <span
          className="absolute inset-0 flex items-center justify-center font-title text-7xl text-palm"
          aria-hidden
        >
          {story.title?.[0]?.toUpperCase()}
        </span>
        {showCover && cover ? (
          <Image
            src={cover}
            alt=""
            fill
            sizes={sizes}
            unoptimized={!canOptimiseImage(cover)}
            onError={() => setFailedSrc(cover)}
            className="object-cover transition-transform duration-700 ease-page group-hover:scale-[1.04] group-focus-visible:scale-[1.04]"
          />
        ) : null}
        <span className="absolute inset-0 bg-[linear-gradient(180deg,rgba(6,6,8,0.55)_0%,transparent_32%,transparent_62%,rgba(6,6,8,0.7)_100%)]" aria-hidden />

        <div className="absolute inset-x-3 top-3 flex items-start justify-between gap-2">
          {chapter ? (
            <span className="hud-label rounded-full border border-white/15 bg-indigo-night/60 px-3 py-1.5 tabular-nums text-on-dark backdrop-blur-sm">
              {String(chapter).padStart(2, "0")}
            </span>
          ) : (
            <span />
          )}
          {finished ? (
            <span className="inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-indigo-night/60 px-2.5 py-1 text-sm font-semibold text-on-dark backdrop-blur-sm">
              <Check className="size-4 text-turmeric" strokeWidth={3} aria-hidden />
              Read
            </span>
          ) : null}
        </div>

        {reading ? (
          <div
            className="absolute inset-x-0 bottom-0 h-1.5 bg-white/20"
            role="progressbar"
            aria-label={`${story.title}: ${percent}% read`}
            aria-valuenow={percent}
            aria-valuemin={0}
            aria-valuemax={100}
          >
            <div className="h-full bg-turmeric" style={{ width: `${percent}%` }} />
          </div>
        ) : null}
      </div>

      <div className="flex flex-1 flex-col p-4 sm:p-5">
        <h3 className="font-display text-[1.3rem] font-semibold leading-[1.15] tracking-[-0.01em] text-ink sm:text-[1.4rem] 3xl:text-[1.55rem]">
          {story.title}
        </h3>
        {blurb ? (
          <p className="mt-2 line-clamp-2 text-[0.95rem] leading-relaxed text-ink-soft 3xl:text-[1.0625rem]">{blurb}</p>
        ) : null}

        <div className="mt-auto flex flex-wrap items-center gap-x-4 gap-y-1.5 pt-4 text-sm text-ink-soft">
          {reading ? (
            <span className="font-semibold text-turmeric">
              Page {current} of {pages}
            </span>
          ) : null}
          {story.estimatedReadTimeMin ? (
            <span className="inline-flex items-center gap-1.5">
              <Clock className="size-4" aria-hidden />
              {story.estimatedReadTimeMin} min
            </span>
          ) : null}
          {pages && !reading ? <span>{pages} pages</span> : null}
          {locked ? (
            <span className="ml-auto inline-flex items-center gap-1.5 font-semibold text-ink">
              <Lock className="size-3.5" aria-hidden />
              Sign in to read
            </span>
          ) : null}
        </div>
      </div>
    </Link>
  );
}
