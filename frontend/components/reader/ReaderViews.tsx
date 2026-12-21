"use client";

import { useEffect, useMemo, useRef, useState, type RefObject } from "react";
import Link from "next/link";
import { useReducedMotion } from "framer-motion";
import { ArrowLeft, ArrowRight, Bookmark, Play, RotateCcw } from "lucide-react";
import type { Page, Story } from "@/types";
import type { FontSize, LineHeight, Theme } from "@/stores/readerStore";
import { CHROME, FONT_SIZE_CLASS, LINE_HEIGHT_CLASS, type ReaderThemeTokens } from "@/components/reader/readerTheme";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { buttonVariants } from "@/components/ui/button";
import { ERA_BANDS, eraBand } from "@/lib/empires";
import { storyCover } from "@/lib/stories";
import { getCachedEmpireDetail } from "@/lib/api";
import { renderStoryMarkdown } from "@/lib/safe-markdown";
import { StageBackdrop, StageContent, StoryArt } from "@/components/reader/Stage";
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
  /** The empire's own colour, used only as ambient light on the title and end cards. */
  empireColor?: string;
  /** Empire painting, the backdrop when a story has no art of its own. */
  empireArt?: string;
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
  "mx-auto flex h-full min-h-0 w-full flex-col overflow-hidden sm:rounded-[var(--radius-card)] sm:border sm:shadow-float [@media(orientation:landscape)_and_(max-height:520px)]:rounded-none [@media(orientation:landscape)_and_(max-height:520px)]:border-0";

function useArtFailure(url?: string | null) {
  const [failedUrl, setFailedUrl] = useState<string | null>(null);
  return {
    failed: Boolean(url && failedUrl === url),
    onError: () => setFailedUrl(url || null),
  };
}

/** Soft dark edges so an illustration sits in the frame like key art. */
function Vignette() {
  return (
    <span
      className="pointer-events-none absolute inset-0 bg-[radial-gradient(125%_100%_at_50%_42%,transparent_58%,rgba(6,6,8,0.42))] shadow-[inset_0_0_0_1px_rgba(255,255,255,0.06)]"
      aria-hidden
    />
  );
}

// Long empire names must wrap on a 360px phone instead of overflowing.
const glassOutline = (size: "md" | "lg" = "lg") =>
  cn(
    buttonVariants({ variant: "outline-dark", size }),
    "max-w-full bg-indigo-night/45 text-center whitespace-normal backdrop-blur-sm",
    size === "lg" ? "h-auto min-h-14 py-3" : "h-auto min-h-11 py-2",
  );

/**
 * The title card: the "press start" moment. The story's art fills the stage
 * with a slow push-in, the title rises, and one gold button begins (or
 * resumes) reading. Shown only when the reader opens a story without a
 * ?page= deep link; it never delays anything and Enter or Space begins.
 */
export function TitleView({
  story,
  empireName,
  timePeriod,
  empireColor,
  empireArt,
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
  const reduceMotion = useReducedMotion();
  const cover = storyCover(story) || empireArt || null;
  const coverAlt = story.pages?.find((p) => p.imageUrl === cover)?.imageDescription || "";
  const art = useArtFailure(cover);
  const pageCount = story.pages?.length || story.pageCount || 0;
  const band = eraBand(timePeriod);
  const eraLabel = band ? ERA_BANDS.find((b) => b.id === band)?.label : null;
  const primaryRef = useRef<HTMLButtonElement>(null);

  // Focus the way in, so Enter or Space begins through the button itself
  // rather than a second global shortcut.
  useEffect(() => {
    primaryRef.current?.focus({ preventScroll: true });
  }, []);

  const meta = [
    eraLabel,
    timePeriod,
    story.estimatedReadTimeMin ? `${story.estimatedReadTimeMin} min` : null,
    pageCount ? `${pageCount} pages` : null,
  ].filter(Boolean);

  return (
    <article
      className="on-dark relative h-full min-h-0 overflow-hidden bg-[#060608] text-[#F4EFE6]"
      aria-labelledby="reader-title"
    >
      <StageBackdrop
        src={cover && !art.failed ? cover : null}
        alt={coverAlt}
        color={empireColor}
        push={!reduceMotion}
        onError={art.onError}
      />

      <StageContent>
        <p className="hud-label flex flex-wrap items-center gap-x-3 gap-y-1.5">
          <span className="text-turmeric">{empireName}</span>
          {meta.map((item) => (
            <span key={item} className="flex items-center gap-3 text-[#D9D3C7]">
              <span className="size-1 rounded-full bg-white/40" aria-hidden />
              {item}
            </span>
          ))}
        </p>

        <h1
          id="reader-title"
          className={cn(
            "text-title mt-4 text-balance motion-safe:animate-[title-rise_800ms_var(--ease-page)_both] sm:mt-5",
            "max-[420px]:text-[2.5rem]",
            "[@media(orientation:landscape)_and_(max-height:520px)]:mt-2 [@media(orientation:landscape)_and_(max-height:520px)]:text-[2.25rem]",
          )}
        >
          {story.title}
        </h1>
        {story.subtitle ? (
          <p
            className={cn(
              "mt-4 max-w-[48ch] text-[1.1875rem] leading-snug text-pretty text-[#F4EFE6]/90 sm:text-[1.375rem]",
              "motion-safe:animate-[title-rise_800ms_var(--ease-page)_120ms_both]",
              "[@media(orientation:landscape)_and_(max-height:520px)]:mt-2 [@media(orientation:landscape)_and_(max-height:520px)]:text-[1.0625rem]",
            )}
          >
            {story.subtitle}
          </p>
        ) : null}

        <div className={cn("mt-7 flex flex-col gap-3 min-[420px]:flex-row min-[420px]:flex-wrap sm:mt-9", "[@media(orientation:landscape)_and_(max-height:520px)]:mt-4")}>
          {resumePage ? (
            <>
              <button
                ref={primaryRef}
                type="button"
                onClick={() => onResume(resumePage)}
                className={buttonVariants({ variant: "primary", size: "lg" })}
              >
                <Play className="size-5 fill-current" aria-hidden />
                Continue from page {resumePage}
              </button>
              <button type="button" onClick={onStart} className={glassOutline()}>
                Start from the beginning
              </button>
            </>
          ) : (
            <button
              ref={primaryRef}
              type="button"
              onClick={onStart}
              className={cn(buttonVariants({ variant: "primary", size: "lg" }), "min-[420px]:min-w-56")}
            >
              <Play className="size-5 fill-current" aria-hidden />
              Begin reading
            </button>
          )}
        </div>
        <p className="mt-3 hidden text-[0.95rem] text-[#BDB7AB] lg:block">Space and the arrow keys turn the pages.</p>

        {bookmarkPages.length > 0 ? (
          <nav aria-label="Your bookmarks" className="mt-6">
            <p className="text-[0.95rem] font-semibold text-[#BDB7AB]">Your bookmarks</p>
            <ul className="mt-2 flex flex-wrap gap-2">
              {bookmarkPages.map((page) => (
                <li key={page}>
                  <button type="button" onClick={() => onResume(page)} className={glassOutline("md")}>
                    <Bookmark aria-hidden />
                    Page {page}
                  </button>
                </li>
              ))}
            </ul>
          </nav>
        ) : null}

        {story.summary ? (
          <p className="mt-8 max-w-[62ch] border-t border-white/15 pt-6 text-[1.0625rem] leading-relaxed text-pretty text-[#D9D3C7]">
            {story.summary}
          </p>
        ) : null}
        <Link
          href="/disclaimer/"
          className="mt-5 inline-flex min-h-11 items-center text-[0.95rem] font-semibold text-[#F4EFE6] underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-current md:hidden"
        >
          AI-written fiction
        </Link>
      </StageContent>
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
        t.text,
        t.line,
        t.focus,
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
        <div
          className={cn(
            "relative hidden min-w-0 overflow-hidden bg-[#1A191F] xl:block xl:h-[42%] xl:shrink-0 @min-[70rem]:h-auto @min-[70rem]:flex-1",
            "[@media(orientation:landscape)_and_(max-height:520px)]:block [@media(orientation:landscape)_and_(max-height:520px)]:h-auto [@media(orientation:landscape)_and_(max-height:520px)]:max-w-[42%] [@media(orientation:landscape)_and_(max-height:520px)]:flex-1",
          )}
        >
          <StoryArt
            src={page.imageUrl!}
            alt={alt}
            sizes="(min-width: 1280px) 60vw, 42vw"
            className="object-cover"
            onError={art.onError}
          />
          <Vignette />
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
        <div
          className={cn(
            "min-h-0 flex-1 overflow-y-auto scrollbar-thin",
            // The shared thumb is white; on a light sheet it would vanish.
            !t.onDark && "[scrollbar-color:rgba(26,33,80,0.32)_transparent]",
          )}
        >
          <div
            className={cn(
              "mx-auto max-w-[68ch] px-5 pb-10 pt-5 sm:px-12 sm:pt-10 xl:px-10 xl:pt-12 3xl:px-16",
              "[@media(orientation:landscape)_and_(max-height:520px)]:px-6 [@media(orientation:landscape)_and_(max-height:520px)]:pt-4",
              // The spread's text page runs to the screen edge; keep the right
              // margin clear for the floating Ask launcher.
              hasArt && "xl:pr-24 3xl:pr-24",
            )}
          >
            {hasArt ? (
              <div
                className={cn(
                  "relative mb-6 aspect-[16/10] overflow-hidden rounded-[var(--radius-card)] bg-[#1A191F] shadow-lift sm:mb-8 xl:hidden",
                  "[@media(orientation:landscape)_and_(max-height:520px)]:hidden",
                )}
              >
                <StoryArt
                  src={page.imageUrl!}
                  alt={alt}
                  sizes="(min-width: 640px) 68ch, 100vw"
                  className="object-cover"
                  onError={art.onError}
                />
                <Vignette />
              </div>
            ) : (
              // A quiet folio gives a text-only page a clear start.
              <p className={cn("hud-label mb-5 font-sans sm:mb-7", t.soft)}>
                Page {String(pageNumber).padStart(2, "0")}
              </p>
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

        {/* The bottom HUD. Dark glass in every theme, like the top bar.
            Three columns that grow to fit their content: Ask stays centred
            under the text while Previous and Next keep to the edges. */}
        <nav
          className={cn(
            "grid shrink-0 grid-cols-[minmax(max-content,1fr)_auto_minmax(max-content,1fr)] items-center gap-2 border-t px-3 py-3 font-sans sm:gap-3 sm:px-6",
            "[@media(orientation:landscape)_and_(max-height:520px)]:py-1.5",
            CHROME.bar,
            // Beats the sheet's navy ring (light themes), which would vanish on the dark bar.
            "[&_:focus-visible]:outline-turmeric!",
          )}
          aria-label="Page navigation"
        >
          <button
            type="button"
            onClick={onPrev}
            className={cn(
              buttonVariants({ variant: "outline", size: "lg" }),
              CHROME.outline,
              "h-12 w-12 justify-self-start px-0 sm:h-14 sm:w-auto sm:px-5",
              "[@media(orientation:landscape)_and_(max-height:520px)]:h-11 [@media(orientation:landscape)_and_(max-height:520px)]:w-11! [@media(orientation:landscape)_and_(max-height:520px)]:px-0!",
            )}
            aria-label={pageNumber === 1 ? "Back to the title page" : "Previous page"}
          >
            <ArrowLeft aria-hidden />
            <span className={"hidden sm:inline [@media(orientation:landscape)_and_(max-height:520px)]:hidden!"}>{pageNumber === 1 ? "Title page" : "Previous"}</span>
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
                "inline-flex h-12 items-center gap-2 justify-self-center rounded-full pl-1.5 pr-4 text-[0.95rem] font-semibold transition-colors sm:h-14 sm:pr-5",
                "[@media(orientation:landscape)_and_(max-height:520px)]:h-11",
                CHROME.launcher,
              )}
            >
              <span
                className={cn("grid size-9 shrink-0 place-items-center rounded-full sm:size-11", "[@media(orientation:landscape)_and_(max-height:520px)]:size-8", CHROME.owlDisc)}
                aria-hidden
              >
                <StoryOwl size={28} crown={false} pose="think" animate={false} />
              </span>
              <span className={"sm:hidden [@media(orientation:landscape)_and_(max-height:520px)]:inline!"}>Ask</span>
              <span className={"hidden whitespace-nowrap sm:inline [@media(orientation:landscape)_and_(max-height:520px)]:hidden!"}>Ask about this story</span>
            </button>
          ) : (
            <span aria-hidden />
          )}

          <button
            type="button"
            onClick={onNext}
            className={cn(
              buttonVariants({ variant: "primary", size: "lg" }),
              "h-12 justify-self-end px-4 sm:h-14 sm:px-7",
              "[@media(orientation:landscape)_and_(max-height:520px)]:h-11",
            )}
          >
            {/* Short labels on phones keep Ask centred between the two edges. */}
            <span className={"sm:hidden [@media(orientation:landscape)_and_(max-height:520px)]:inline!"}>{isLast ? "Finish" : "Next"}</span>
            <span className={"hidden sm:inline [@media(orientation:landscape)_and_(max-height:520px)]:hidden!"}>{isLast ? "Finish story" : "Next page"}</span>
            <ArrowRight aria-hidden />
          </button>
        </nav>
      </div>
    </article>
  );
}

/** The end card: the last illustration as key art, what's next, and the way home. */
export function FinishView({
  story,
  empireName,
  empireHref,
  empireColor,
  empireArt,
  onReadAgain,
  onBack,
}: ReaderViewProps & { onReadAgain: () => void; onBack: () => void }) {
  const lastArt = [...(story.pages || [])].reverse().find((p) => p.imageUrl);
  const src = lastArt?.imageUrl || empireArt || null;
  const art = useArtFailure(src);
  const pageCount = story.pages?.length || 0;
  // Only what the empire page already cached: the end card adds no request.
  const next = useMemo(() => {
    const list = getCachedEmpireDetail(story.empireId)?.stories ?? [];
    const index = list.findIndex((s) => s.id === story.id);
    return index >= 0 ? (list[index + 1] ?? null) : null;
  }, [story.empireId, story.id]);

  return (
    <article
      className="on-dark relative h-full min-h-0 overflow-hidden bg-[#060608] text-[#F4EFE6]"
      aria-labelledby="reader-finished"
    >
      <StageBackdrop
        src={src && !art.failed ? src : null}
        alt={lastArt?.imageDescription || ""}
        color={empireColor}
        push={false}
        onError={art.onError}
      />

      <StageContent>
        <p className="hud-label text-turmeric">
          {empireName}
          <span className="text-[#D9D3C7]"> · {pageCount} pages read</span>
        </p>
        <h1
          id="reader-finished"
          className={cn(
            "text-title mt-4 motion-safe:animate-[title-rise_800ms_var(--ease-page)_both]",
            "max-[420px]:text-[2.75rem]",
            "[@media(orientation:landscape)_and_(max-height:520px)]:mt-2 [@media(orientation:landscape)_and_(max-height:520px)]:text-[2.25rem]",
          )}
        >
          The end
        </h1>
        <p className={cn("mt-4 max-w-[48ch] font-display text-[1.375rem] leading-snug text-pretty sm:text-[1.625rem]", "[@media(orientation:landscape)_and_(max-height:520px)]:mt-2 [@media(orientation:landscape)_and_(max-height:520px)]:text-[1.125rem]")}>
          You finished {story.title}.
        </p>
        <p className="mt-2 max-w-[56ch] text-[1.0625rem] leading-relaxed text-[#D9D3C7]">
          {next
            ? `Up next from the ${empireName}: ${next.title}.`
            : `The ${empireName} has more stories on its shelf, and every empire in the library has its own.`}
        </p>

        <div className={cn("mt-7 flex flex-col gap-3 min-[420px]:flex-row min-[420px]:flex-wrap", "[@media(orientation:landscape)_and_(max-height:520px)]:mt-4")}>
          {next ? (
            <Link
              href={`/empires/${story.empireId}/story/${next.id}/`}
              className={buttonVariants({ variant: "primary", size: "lg" })}
            >
              <Play className="size-5 fill-current" aria-hidden />
              Next story
            </Link>
          ) : (
            <Link href={empireHref} className={buttonVariants({ variant: "primary", size: "lg" })}>
              Choose another story
              <ArrowRight aria-hidden />
            </Link>
          )}
          <Link href={next ? empireHref : "/empires/"} className={glassOutline()}>
            {next ? `Back to the ${empireName}` : "Browse all empires"}
          </Link>
        </div>

        <div className="mt-4 flex flex-wrap gap-3">
          <button type="button" onClick={onBack} className={glassOutline("md")}>
            <ArrowLeft aria-hidden />
            Back to the last page
          </button>
          <button type="button" onClick={onReadAgain} className={glassOutline("md")}>
            <RotateCcw aria-hidden />
            Read it again
          </button>
        </div>
      </StageContent>
    </article>
  );
}
