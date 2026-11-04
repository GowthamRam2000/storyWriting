"use client";

import { useMemo, useState, type RefObject } from "react";
import Link from "next/link";
import { ArrowLeft, ArrowRight, BookOpen, Bookmark, Clock, RotateCcw } from "lucide-react";
import type { Page, Story } from "@/types";
import type { FontSize, LineHeight, Theme } from "@/stores/readerStore";
import { FONT_SIZE_CLASS, LINE_HEIGHT_CLASS, type ReaderThemeTokens } from "@/components/reader/readerTheme";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { buttonVariants } from "@/components/ui/button";
import { ERA_BANDS, ERA_CLASSES, eraBand } from "@/lib/empires";
import { storyCover } from "@/lib/stories";
import { renderStoryMarkdown } from "@/lib/safe-markdown";
import { cn } from "@/lib/utils";

export interface ReaderViewProps {
  story: Story;
  t: ReaderThemeTokens;
  theme: Theme;
  fontSize: FontSize;
  lineHeight: LineHeight;
  empireName: string;
  empireHref: string;
  timePeriod?: string;
}

/*
 * Layout modes, spelled out as full class names for Tailwind:
 *  - phones and tablets: one column, illustration on top at 16:10;
 *  - short landscape phones (max-height 520px): illustration beside the text
 *    so it never pushes the prose off screen;
 *  - xl and up (story guide docked on the right): the page fills the book
 *    area, which is a size container. Illustrated pages show the art as a
 *    banner across the top, or, once the book area is 70rem wide, as the left
 *    half of an open-book spread. Text-only pages centre a 68ch column with
 *    real margins. No art is ever borrowed or repeated from another page.
 */
const SHEET =
  "mx-auto flex h-full min-h-0 w-full flex-col overflow-hidden sm:rounded-[var(--radius-card)] sm:border sm:shadow-lift [@media(orientation:landscape)_and_(max-height:520px)]:rounded-none [@media(orientation:landscape)_and_(max-height:520px)]:border-0";

function useArtFailure(url?: string | null) {
  const [failedUrl, setFailedUrl] = useState<string | null>(null);
  return {
    failed: Boolean(url && failedUrl === url),
    onError: () => setFailedUrl(url || null),
  };
}

function primaryOnTheme(size: "md" | "lg" = "lg") {
  return buttonVariants({ variant: "primary", size });
}

function secondaryOnTheme(t: ReaderThemeTokens, size: "md" | "lg" = "lg") {
  return cn(buttonVariants({ variant: "outline", size }), t.outline);
}

function EraChip({ timePeriod, onDark }: { timePeriod?: string; onDark: boolean }) {
  const band = eraBand(timePeriod);
  if (!band) return null;
  const label = ERA_BANDS.find((b) => b.id === band)?.label;
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-3 py-0.5 text-sm font-semibold",
        // Era colours never sit on indigo (DESIGN.md), so Night uses a neutral chip.
        onDark ? "bg-white/12 text-on-dark" : ERA_CLASSES[band].fill,
      )}
    >
      {label}
    </span>
  );
}

/** The opening spread: cover art large, title, where and when, and one clear way in. */
export function TitleView({
  story,
  t,
  empireName,
  timePeriod,
  resumePage,
  bookmarkPages = [],
  onStart,
  onResume,
}: ReaderViewProps & {
  resumePage: number | null;
  /** 1-based pages the reader bookmarked in this story. */
  bookmarkPages?: number[];
  onStart: () => void;
  onResume: (page: number) => void;
}) {
  const cover = storyCover(story);
  const coverAlt = story.pages?.find((p) => p.imageUrl === cover)?.imageDescription || "";
  const art = useArtFailure(cover);
  const showArt = Boolean(cover && !art.failed);
  const pageCount = story.pages?.length || story.pageCount || 0;

  return (
    <article
      className={cn(
        SHEET,
        t.page,
        t.line,
        "overflow-y-auto sm:max-w-[52rem] lg:max-w-[60rem] xl:max-w-none xl:flex-row xl:overflow-hidden [@media(orientation:landscape)_and_(max-height:520px)]:max-w-none [@media(orientation:landscape)_and_(max-height:520px)]:flex-row [@media(orientation:landscape)_and_(max-height:520px)]:overflow-hidden",
      )}
      aria-labelledby="reader-title"
    >
      {showArt && (
        <div className="relative mx-4 mt-4 aspect-[16/10] shrink-0 overflow-hidden rounded-[var(--radius-card)] bg-palm sm:mx-6 sm:mt-6 xl:m-0 xl:aspect-auto xl:basis-1/2 xl:rounded-none 3xl:basis-[60%] [@media(orientation:landscape)_and_(max-height:520px)]:m-0 [@media(orientation:landscape)_and_(max-height:520px)]:aspect-auto [@media(orientation:landscape)_and_(max-height:520px)]:basis-[42%] [@media(orientation:landscape)_and_(max-height:520px)]:rounded-none">
          {/* eslint-disable-next-line @next/next/no-img-element -- story art is served by the backend image proxy, not a static asset */}
          <img
            src={cover!}
            alt={coverAlt}
            className="absolute inset-0 size-full object-cover"
            decoding="async"
            onError={art.onError}
          />
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col px-5 pb-8 pt-6 sm:px-10 sm:pb-10 sm:pt-8 xl:overflow-y-auto xl:px-14 3xl:px-20 [@media(orientation:landscape)_and_(max-height:520px)]:overflow-y-auto [@media(orientation:landscape)_and_(max-height:520px)]:px-6 [@media(orientation:landscape)_and_(max-height:520px)]:py-5">
        <div className="my-auto max-w-[38rem]">
          <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
            <span className="font-display text-[1.125rem] font-semibold">{empireName}</span>
            <EraChip timePeriod={timePeriod} onDark={t.onDark} />
          </div>

          <h1 id="reader-title" className="mt-4 text-display-2 text-balance [@media(orientation:landscape)_and_(max-height:520px)]:text-[2rem]">
            {story.title}
          </h1>
          {story.subtitle ? (
            <p className={cn("mt-3 text-[1.25rem] leading-snug text-pretty", t.soft)}>{story.subtitle}</p>
          ) : null}

          <div className={cn("mt-5 flex flex-wrap items-center gap-x-5 gap-y-2 text-[0.95rem]", t.soft)}>
            {story.estimatedReadTimeMin ? (
              <span className="inline-flex items-center gap-1.5">
                <Clock className="size-4" aria-hidden />
                {story.estimatedReadTimeMin} min read
              </span>
            ) : null}
            {pageCount ? (
              <span className="inline-flex items-center gap-1.5">
                <BookOpen className="size-4" aria-hidden />
                {pageCount} pages
              </span>
            ) : null}
            <Link
              href="/disclaimer/"
              className="font-semibold underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-current md:hidden"
            >
              AI-written fiction
            </Link>
          </div>

          <div className="mt-7 flex flex-col gap-3 sm:flex-row sm:flex-wrap">
            {resumePage ? (
              <>
                <button type="button" onClick={() => onResume(resumePage)} className={primaryOnTheme()}>
                  Continue from page {resumePage}
                  <ArrowRight aria-hidden />
                </button>
                <button type="button" onClick={onStart} className={secondaryOnTheme(t)}>
                  Start from the beginning
                </button>
              </>
            ) : (
              <button type="button" onClick={onStart} className={cn(primaryOnTheme(), "sm:min-w-56")}>
                Start reading
                <ArrowRight aria-hidden />
              </button>
            )}
          </div>

          {bookmarkPages.length > 0 ? (
            <nav aria-label="Your bookmarks" className="mt-6">
              <p className={cn("text-[0.95rem] font-semibold", t.soft)}>Your bookmarks</p>
              <ul className="mt-2 flex flex-wrap gap-2">
                {bookmarkPages.map((page) => (
                  <li key={page}>
                    <button type="button" onClick={() => onResume(page)} className={secondaryOnTheme(t, "md")}>
                      <Bookmark aria-hidden />
                      Page {page}
                    </button>
                  </li>
                ))}
              </ul>
            </nav>
          ) : null}

          {story.summary ? (
            <p className={cn("mt-8 border-t pt-6 text-[1.0625rem] leading-relaxed text-pretty", t.soft, t.line)}>
              {story.summary}
            </p>
          ) : null}
        </div>
      </div>
    </article>
  );
}

/** One page of the story; see the layout notes above SHEET. */
export function PageView({
  t,
  fontSize,
  lineHeight,
  page,
  pageNumber,
  totalPages,
  onPrev,
  onNext,
  showAsk,
  onAsk,
  qaOpen,
  qaLauncherRef,
}: ReaderViewProps & {
  page: Page;
  pageNumber: number;
  totalPages: number;
  onPrev: () => void;
  onNext: () => void;
  /** False from lg up, where Ask is a floating launcher instead. */
  showAsk: boolean;
  onAsk: () => void;
  qaOpen: boolean;
  qaLauncherRef: RefObject<HTMLButtonElement | null>;
}) {
  const art = useArtFailure(page.imageUrl);
  const hasArt = Boolean(page.imageUrl && !art.failed);
  const alt = page.imageDescription || `Illustration for page ${pageNumber}`;
  const html = useMemo(() => renderStoryMarkdown(page.content || ""), [page.content]);
  const isLast = pageNumber >= totalPages;

  return (
    <article
      className={cn(
        SHEET,
        t.page,
        t.line,
        // The sheet's own font sets the ch unit, so the text column is sized to
        // the reader's 68ch measure at every text size.
        "font-display",
        FONT_SIZE_CLASS[fontSize],
        // From xl the page fills the book area; it never floats in empty space.
        "sm:max-w-[calc(68ch+6rem)] xl:max-w-none",
        hasArt && "[@media(orientation:landscape)_and_(max-height:520px)]:max-w-none [@media(orientation:landscape)_and_(max-height:520px)]:flex-row @min-[70rem]:flex-row",
      )}
      aria-label={`Page ${pageNumber} of ${totalPages}`}
    >
      {hasArt && (
        // xl: a banner across the top of the page (at most 40% of its height);
        // a wide book area (70rem+) or a short landscape phone: the left half.
        <div className="relative hidden min-w-0 bg-palm xl:block xl:h-[40%] xl:shrink-0 @min-[70rem]:h-auto @min-[70rem]:flex-1 [@media(orientation:landscape)_and_(max-height:520px)]:block [@media(orientation:landscape)_and_(max-height:520px)]:h-auto [@media(orientation:landscape)_and_(max-height:520px)]:max-w-[42%] [@media(orientation:landscape)_and_(max-height:520px)]:flex-1">
          {/* eslint-disable-next-line @next/next/no-img-element -- story art is served by the backend image proxy, not a static asset */}
          <img
            src={page.imageUrl}
            alt={alt}
            className="absolute inset-0 size-full object-cover"
            decoding="async"
            onError={art.onError}
          />
        </div>
      )}

      <div
        className={cn(
          "relative flex min-h-0 min-w-0 flex-1 flex-col",
          hasArt && "@min-[70rem]:w-[min(50%,calc(68ch+8rem))] @min-[70rem]:flex-none",
        )}
      >
        {hasArt && (
          <span
            className={cn(
              "pointer-events-none absolute inset-y-0 left-0 z-10 hidden w-6 bg-gradient-to-r to-transparent @min-[70rem]:block",
              t.gutterShade,
            )}
            aria-hidden
          />
        )}
        <div className="min-h-0 flex-1 overflow-y-auto scrollbar-thin">
          <div
            className={cn(
              "mx-auto max-w-[68ch] px-5 pb-10 pt-5 sm:px-12 sm:pt-10 xl:px-10 xl:pt-12 3xl:px-16 [@media(orientation:landscape)_and_(max-height:520px)]:px-6 [@media(orientation:landscape)_and_(max-height:520px)]:pt-4",
              // The spread's text page runs to the screen edge; keep the right
              // margin clear for the floating Ask launcher.
              hasArt && "xl:pr-24 3xl:pr-24",
            )}
          >
            {hasArt ? (
              <div className="relative mb-6 aspect-[16/10] overflow-hidden rounded-[var(--radius-card)] bg-palm sm:mb-8 xl:hidden [@media(orientation:landscape)_and_(max-height:520px)]:hidden">
                {/* eslint-disable-next-line @next/next/no-img-element -- story art is served by the backend image proxy, not a static asset */}
                <img
                  src={page.imageUrl}
                  alt={alt}
                  className="absolute inset-0 size-full object-cover"
                  decoding="async"
                  onError={art.onError}
                />
              </div>
            ) : (
              // A quiet folio gives a text-only page a clear start.
              <p className={cn("mb-5 text-[0.95rem] font-medium sm:mb-7", t.soft)}>Page {pageNumber}</p>
            )}
            <div
              className={cn(
                "reader-story-prose",
                pageNumber === 1 && "reader-story-prose--opening",
                LINE_HEIGHT_CLASS[lineHeight],
              )}
              dangerouslySetInnerHTML={{ __html: html }}
            />
          </div>
        </div>

        {/* Three columns that grow to fit their content: Ask stays centred under
            the text while Previous and Next keep to the edges. */}
        <nav
          className={cn(
            "grid shrink-0 grid-cols-[minmax(max-content,1fr)_auto_minmax(max-content,1fr)] items-center gap-2 border-t px-3 py-3 font-sans sm:gap-3 sm:px-6 [@media(orientation:landscape)_and_(max-height:520px)]:py-1.5",
            t.line,
          )}
          aria-label="Page navigation"
        >
          <button
            type="button"
            onClick={onPrev}
            className={cn(
              secondaryOnTheme(t),
              "h-12 w-12 justify-self-start px-0 sm:h-14 sm:w-auto sm:px-5 [@media(orientation:landscape)_and_(max-height:520px)]:h-11 [@media(orientation:landscape)_and_(max-height:520px)]:w-11! [@media(orientation:landscape)_and_(max-height:520px)]:px-0!",
            )}
            aria-label={pageNumber === 1 ? "Back to the title page" : "Previous page"}
          >
            <ArrowLeft aria-hidden />
            <span className="hidden sm:inline [@media(orientation:landscape)_and_(max-height:520px)]:hidden!">{pageNumber === 1 ? "Title page" : "Previous"}</span>
          </button>

          {showAsk ? (
            <button
              ref={qaLauncherRef}
              type="button"
              onClick={onAsk}
              aria-expanded={qaOpen}
              aria-haspopup="dialog"
              aria-label="Ask about this story"
              className={cn(
                "inline-flex h-12 items-center gap-2 justify-self-center rounded-full pl-1.5 pr-4 text-[0.95rem] font-semibold transition-colors sm:h-14 sm:pr-5 [@media(orientation:landscape)_and_(max-height:520px)]:h-11",
                t.onDark
                  ? "border border-turmeric/80 bg-white/12 text-on-dark hover:bg-white/20"
                  : "bg-indigo text-on-dark hover:bg-indigo-raised",
              )}
            >
              <span className="grid size-9 shrink-0 place-items-center rounded-full bg-palm-soft sm:size-11 [@media(orientation:landscape)_and_(max-height:520px)]:size-8" aria-hidden>
                <StoryOwl size={28} crown={false} pose="think" animate={false} />
              </span>
              <span className="sm:hidden [@media(orientation:landscape)_and_(max-height:520px)]:inline!">Ask</span>
              <span className="hidden whitespace-nowrap sm:inline [@media(orientation:landscape)_and_(max-height:520px)]:hidden!">Ask about this story</span>
            </button>
          ) : (
            <span aria-hidden />
          )}

          <button
            type="button"
            onClick={onNext}
            className={cn(
              primaryOnTheme(),
              "h-12 justify-self-end px-4 sm:h-14 sm:px-7 [@media(orientation:landscape)_and_(max-height:520px)]:h-11",
            )}
          >
            {/* Short labels on phones keep Ask centred between the two edges. */}
            <span className="sm:hidden [@media(orientation:landscape)_and_(max-height:520px)]:inline!">{isLast ? "Finish" : "Next"}</span>
            <span className="hidden sm:inline [@media(orientation:landscape)_and_(max-height:520px)]:hidden!">{isLast ? "Finish story" : "Next page"}</span>
            <ArrowRight aria-hidden />
          </button>
        </nav>
      </div>
    </article>
  );
}

/** A quiet ending: what you finished and where to go next. */
export function FinishView({
  story,
  t,
  empireName,
  empireHref,
  onReadAgain,
  onBack,
}: ReaderViewProps & { onReadAgain: () => void; onBack: () => void }) {
  const lastArt = [...(story.pages || [])].reverse().find((p) => p.imageUrl);
  const art = useArtFailure(lastArt?.imageUrl);
  const showArt = Boolean(lastArt?.imageUrl && !art.failed);
  const pageCount = story.pages?.length || 0;

  return (
    <article
      className={cn(
        SHEET,
        t.page,
        t.line,
        "overflow-y-auto sm:max-w-[52rem] lg:max-w-[60rem] xl:max-w-none xl:flex-row xl:overflow-hidden [@media(orientation:landscape)_and_(max-height:520px)]:max-w-none [@media(orientation:landscape)_and_(max-height:520px)]:flex-row [@media(orientation:landscape)_and_(max-height:520px)]:overflow-hidden",
      )}
      aria-labelledby="reader-finished"
    >
      {showArt && (
        <div className="relative mx-4 mt-4 aspect-[16/10] shrink-0 overflow-hidden rounded-[var(--radius-card)] bg-palm sm:mx-6 sm:mt-6 xl:m-0 xl:aspect-auto xl:basis-[50%] xl:rounded-none 3xl:basis-[56%] [@media(orientation:landscape)_and_(max-height:520px)]:m-0 [@media(orientation:landscape)_and_(max-height:520px)]:aspect-auto [@media(orientation:landscape)_and_(max-height:520px)]:basis-[38%] [@media(orientation:landscape)_and_(max-height:520px)]:rounded-none">
          {/* eslint-disable-next-line @next/next/no-img-element -- story art is served by the backend image proxy, not a static asset */}
          <img
            src={lastArt!.imageUrl}
            alt={lastArt!.imageDescription || ""}
            className="absolute inset-0 size-full object-cover"
            decoding="async"
            onError={art.onError}
          />
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col px-5 pb-8 pt-6 sm:px-10 sm:pb-10 sm:pt-8 xl:overflow-y-auto xl:px-14 3xl:px-20 [@media(orientation:landscape)_and_(max-height:520px)]:overflow-y-auto [@media(orientation:landscape)_and_(max-height:520px)]:px-6 [@media(orientation:landscape)_and_(max-height:520px)]:py-5">
        <div className="my-auto max-w-[36rem]">
          <span className="block h-1 w-14 rounded-full bg-turmeric" aria-hidden />
          <h1 id="reader-finished" className="mt-5 text-display-3 text-balance">
            You finished {story.title}
          </h1>
          <p className={cn("mt-4 text-[1.0625rem] leading-relaxed text-pretty", t.soft)}>
            That was all {pageCount} pages. The {empireName} has more stories on its shelf, and every empire in
            the library has its own.
          </p>

          <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:flex-wrap">
            <Link href={empireHref} className={primaryOnTheme()}>
              Choose another story
              <ArrowRight aria-hidden />
            </Link>
            <Link href="/empires/" className={secondaryOnTheme(t)}>
              Browse all empires
            </Link>
          </div>

          <div className="mt-4 flex flex-wrap gap-3">
            <button
              type="button"
              onClick={onBack}
              className={secondaryOnTheme(t, "md")}
            >
              <ArrowLeft aria-hidden />
              Back to the last page
            </button>
            <button
              type="button"
              onClick={onReadAgain}
              className={secondaryOnTheme(t, "md")}
            >
              <RotateCcw aria-hidden />
              Read it again
            </button>
          </div>
        </div>
      </div>
    </article>
  );
}
