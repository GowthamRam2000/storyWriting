"use client";

import type { ReactNode, SyntheticEvent } from "react";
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
  decoding = "async",
  className,
  onError,
  onSize,
}: {
  src: string;
  alt: string;
  sizes: string;
  priority?: boolean;
  /** "sync" where the picture must be there in the first frame, not a moment later. */
  decoding?: "sync" | "async";
  className?: string;
  onError?: () => void;
  /** Natural size, once the picture has loaded. */
  onSize?: (width: number, height: number) => void;
}) {
  const onLoad = onSize
    ? (e: SyntheticEvent<HTMLImageElement>) => onSize(e.currentTarget.naturalWidth, e.currentTarget.naturalHeight)
    : undefined;
  if (src.startsWith("/")) {
    return <Image src={src} alt={alt} fill sizes={sizes} priority={priority} decoding={decoding} className={className} onError={onError} onLoad={onLoad} />;
  }
  return (
    // eslint-disable-next-line @next/next/no-img-element -- story art is served by the backend image proxy, not a static asset
    <img
      src={src}
      alt={alt}
      className={cn("absolute inset-0 size-full", className)}
      decoding={decoding}
      fetchPriority={priority ? "high" : undefined}
      onError={onError}
      onLoad={onLoad}
    />
  );
}

/**
 * Key art behind a set-piece card (the title and end cards). By day it is a
 * plate facing the words, cut clean; at night it is full-bleed under scrims.
 * Those scrims are a reading side on the left, a floor, a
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
      <div className="film-grain size-full overflow-hidden light:absolute light:inset-0 light:max-md:bottom-[30%] light:size-auto light:md:left-[52%]">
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
        <div className="glaze light:hidden absolute inset-0" aria-hidden />
        <div
          className="light:hidden absolute inset-0 bg-[linear-gradient(90deg,rgb(var(--shade)/0.92)_0%,rgb(var(--shade)/0.62)_32%,transparent_66%)] max-md:bg-[linear-gradient(180deg,rgb(var(--shade)/0.5)_0%,rgb(var(--shade)/0.1)_14%,rgb(var(--shade)/0.74)_40%,rgb(var(--shade)/0.92)_62%,rgb(var(--shade)/0.97)_100%)]"
          aria-hidden
        />
        <div className="light:hidden absolute inset-x-0 bottom-0 h-[52%] bg-[linear-gradient(180deg,transparent,rgb(var(--shade)/0.86)_60%,var(--color-indigo-night))]" aria-hidden />
        <div className="light:hidden absolute inset-0 bg-[radial-gradient(120%_90%_at_60%_40%,transparent_62%,rgb(var(--shade)/0.45))]" aria-hidden />
        {/* Under the HUD or back link at the top edge. */}
        <div className="light:hidden absolute inset-x-0 top-0 h-28 bg-[linear-gradient(180deg,rgb(var(--shade)/0.7),transparent)]" aria-hidden />
        <div
          className="light:hidden absolute -bottom-[30%] -left-[10%] size-[70%] rounded-full opacity-20 blur-[120px]"
          style={{ backgroundColor: color || "#FFB627" }}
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
export function StageContent({
  children,
  top,
  narrow = false,
}: {
  children: ReactNode;
  top?: ReactNode;
  /** Half the width, beside a whole painting rather than over a wide one. */
  narrow?: boolean;
}) {
  return (
    <div className="relative z-10 flex h-full flex-col overflow-y-auto scrollbar-thin">
      {top}
      <div
        className={cn(
          "flex flex-1 flex-col justify-end px-5 pb-8 sm:px-10 sm:pb-12 lg:px-16 xl:pb-16 3xl:px-24",
          top ? "pt-8" : "pt-20",
          "[@media(orientation:landscape)_and_(max-height:520px)]:pl-[max(1.5rem,env(safe-area-inset-left))] [@media(orientation:landscape)_and_(max-height:520px)]:pr-[max(1.5rem,env(safe-area-inset-right))] [@media(orientation:landscape)_and_(max-height:520px)]:pb-5",
          top ? "[@media(orientation:landscape)_and_(max-height:520px)]:pt-4" : "[@media(orientation:landscape)_and_(max-height:520px)]:pt-16",
        )}
      >
        <div
          className={cn(
            "relative isolate max-w-[62rem] before:absolute before:-inset-x-8 before:-inset-y-6 before:-z-10 before:rounded-[3rem] before:bg-indigo-night/75 before:blur-2xl light:md:max-w-[42vw] light:before:hidden",
            narrow
              ? "md:max-w-[min(62rem,46vw)] light:max-md:portrait:-mx-5 light:max-md:portrait:max-w-none light:max-md:portrait:border-t light:max-md:portrait:border-line light:max-md:portrait:bg-indigo-night light:max-md:portrait:px-5 light:max-md:portrait:pt-6 light:sm:max-md:portrait:-mx-10 light:sm:max-md:portrait:px-10 [@media(orientation:landscape)_and_(max-height:520px)]:max-w-[calc(48vw-max(1.5rem,env(safe-area-inset-left)))]"
              : "md:max-w-[min(62rem,60vw)] light:max-md:-mx-5 light:max-md:max-w-none light:max-md:border-t light:max-md:border-line light:max-md:bg-indigo-night light:max-md:px-5 light:max-md:pt-6 light:sm:max-md:-mx-10 light:sm:max-md:px-10",
          )}
        >
          {children}
        </div>
      </div>
    </div>
  );
}
