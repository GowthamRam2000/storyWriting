"use client";

import type { ReactNode } from "react";
import Image from "next/image";
import { cn } from "@/lib/utils";

/**
 * Story art. Local files go through next/image; backend URLs stay a plain
 * <img> because next.config only allows the production hosts, and an unlisted
 * host would throw at render (local dev serves art from http://localhost).
 */
export function StoryArt({
  src,
  alt,
  sizes,
  priority = false,
  className,
  onError,
}: {
  src: string;
  alt: string;
  sizes: string;
  priority?: boolean;
  className?: string;
  onError?: () => void;
}) {
  if (src.startsWith("/")) {
    return <Image src={src} alt={alt} fill sizes={sizes} priority={priority} className={className} onError={onError} />;
  }
  return (
    // eslint-disable-next-line @next/next/no-img-element -- story art is served by the backend image proxy, not a static asset
    <img
      src={src}
      alt={alt}
      className={cn("absolute inset-0 size-full", className)}
      decoding="async"
      fetchPriority={priority ? "high" : undefined}
      onError={onError}
    />
  );
}

/**
 * Full-bleed key art behind a set-piece card (the title and end cards). Scrims
 * follow the EmpireStage recipe: a reading side on the left, a floor, a
 * vignette, and the empire's colour as light from below.
 */
export function StageBackdrop({
  src,
  alt,
  color,
  push,
  onError,
}: {
  src: string | null;
  alt: string;
  color?: string;
  push: boolean;
  onError?: () => void;
}) {
  return (
    <div className="absolute inset-0">
      <div className="film-grain size-full overflow-hidden">
        {src ? (
          <StoryArt
            src={src}
            alt={alt}
            sizes="100vw"
            priority
            onError={onError}
            className={cn("object-cover object-[center_35%]", push && "animate-[ken-burns_24s_ease-out_forwards]")}
          />
        ) : null}
        <div
          className="absolute inset-0 bg-[linear-gradient(90deg,rgba(6,6,8,0.92)_0%,rgba(6,6,8,0.66)_36%,rgba(6,6,8,0.12)_70%,rgba(6,6,8,0.3)_100%)] max-md:bg-[linear-gradient(180deg,rgba(6,6,8,0.5)_0%,rgba(6,6,8,0.1)_14%,rgba(6,6,8,0.74)_40%,rgba(6,6,8,0.92)_62%,rgba(6,6,8,0.97)_100%)]"
          aria-hidden
        />
        <div className="absolute inset-x-0 bottom-0 h-[52%] bg-[linear-gradient(180deg,transparent,rgba(6,6,8,0.86)_60%,#060608)]" aria-hidden />
        <div className="absolute inset-0 bg-[radial-gradient(120%_90%_at_60%_40%,transparent_55%,rgba(0,0,0,0.55))]" aria-hidden />
        {/* Under the HUD or back link at the top edge. */}
        <div className="absolute inset-x-0 top-0 h-28 bg-[linear-gradient(180deg,rgba(6,6,8,0.7),transparent)]" aria-hidden />
        <div
          className="absolute -bottom-[30%] -left-[10%] size-[70%] rounded-full opacity-20 blur-[120px]"
          style={{ backgroundColor: color || "#F2B441" }}
          aria-hidden
        />
      </div>
    </div>
  );
}

/**
 * Content layer of a set-piece: scrolls on its own and sits at the lower left.
 * The text block carries its own soft scrim, so it stays on a dark ground
 * even when a long title or summary scrolls it over bright art.
 */
export function StageContent({ children, top }: { children: ReactNode; top?: ReactNode }) {
  return (
    <div className="relative z-10 flex h-full flex-col overflow-y-auto scrollbar-thin">
      {top}
      <div
        className={cn(
          "flex flex-1 flex-col justify-end px-5 pb-8 sm:px-10 sm:pb-12 lg:px-16 xl:pb-16 3xl:px-24",
          top ? "pt-8" : "pt-20",
          "[@media(orientation:landscape)_and_(max-height:520px)]:px-6 [@media(orientation:landscape)_and_(max-height:520px)]:pb-5",
          top ? "[@media(orientation:landscape)_and_(max-height:520px)]:pt-4" : "[@media(orientation:landscape)_and_(max-height:520px)]:pt-16",
        )}
      >
        <div className="relative isolate max-w-[62rem] before:absolute before:-inset-x-8 before:-inset-y-6 before:-z-10 before:rounded-[3rem] before:bg-[#060608]/75 before:blur-2xl md:max-w-[min(62rem,60vw)]">
          {children}
        </div>
      </div>
    </div>
  );
}
