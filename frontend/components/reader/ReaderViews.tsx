"use client";

import { Fragment, useEffect, useMemo, useRef, useState, type CSSProperties, type RefObject } from "react";
import Link from "next/link";
import { useReducedMotion } from "framer-motion";
import { ArrowLeft, ArrowRight, Bookmark, Headphones, Play, RotateCcw } from "lucide-react";
import type { Page, Story } from "@/types";
import { useReaderStore, type TextPrefs, type Theme } from "@/stores/readerStore";
import { LampGlyph } from "@/components/icons/Glyphs";
import { CHROME, FONT_SIZE_CLASS, faceClass, LINE_HEIGHT_CLASS, type ReaderThemeTokens } from "@/components/reader/readerTheme";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { buttonVariants } from "@/components/ui/button";
import { storyCover } from "@/lib/stories";
import { getCachedEmpireDetail } from "@/lib/api";
import { renderStoryMarkdown } from "@/lib/safe-markdown";
import { useNoticePending } from "@/components/legal/FirstStoryFictionNotice";
import { LookChip, type Looking } from "@/components/reader/LookInside";
import { TitleStage } from "@/components/reader/TitleStage";
import { useTravelStore } from "@/stores/travelStore";
import { StageBackdrop, StageContent, StoryArt } from "@/components/reader/Stage";
import { OrnamentRule } from "@/components/reader/PageOrnament";
import { cn } from "@/lib/utils";
import { useSay, useTitled } from "@/stores/languageStore";

export interface ReaderViewProps {
  story: Story;
  t: ReaderThemeTokens;
  theme: Theme;
  prefs: TextPrefs;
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
      className="pointer-events-none absolute inset-0 bg-[radial-gradient(125%_100%_at_50%_42%,transparent_58%,rgb(var(--shade)/0.42))] shadow-[inset_0_0_0_1px_rgba(255,255,255,0.06)]"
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

/** Stories whose opening has played since the page was loaded: it runs short the next time. */
const openedThisVisit = new Set<string>();
/** Longer than this, a summary is cut to a few lines so the painting keeps its room. */
const SHORT_SUMMARY = 180;

/**
 * The title card: the "press start" moment. The painting comes alive first,
 * then the title rises word by word and one gold button begins (or resumes)
 * reading. Shown only when the reader opens a story without a ?page= deep
 * link. Any key or touch brings everything in at once, and Enter or Space
 * begins even before the button can be seen.
 */
export function TitleView({
  story,
  empireName,
  timePeriod,
  empireColor,
  empireArt,
  resumePage,
  bookmarkPages = [],
  onListen,
  listenMinutes,
  onStart,
  onResume,
}: ReaderViewProps & {
  resumePage: number | null;
  /** 1-based pages the reader bookmarked in this story. */
  bookmarkPages?: number[];
  onListen?: () => void;
  /** How long the recording runs, in minutes. */
  listenMinutes?: number;
  onStart: () => void;
  onResume: (page: number) => void;
}) {
  const say = useSay();
  const keepStill = useReaderStore((s) => s.still);
  const still = (useReducedMotion() ?? false) || keepStill;
  const own = useArtFailure(storyCover(story));
  const spare = useArtFailure(empireArt);
  const cover = (!own.failed && storyCover(story)) || (!spare.failed && empireArt) || null;
  const coverAlt = story.pages?.find((p) => p.imageUrl === cover)?.imageDescription || "";
  const onArtError = cover === empireArt ? spare.onError : own.onError;

  const noticePending = useNoticePending();
  const travelling = useTravelStore((s) => s.trip !== null);
  const [carried] = useState(travelling);
  const play = !noticePending && !travelling;
  const [seen] = useState(() => openedThisVisit.has(story.id));
  const quick = seen || resumePage !== null;
  const [hurry, setHurry] = useState(false);
  useEffect(() => {
    if (!play) return;
    openedThisVisit.add(story.id);
    const now = () => setHurry(true);
    window.addEventListener("pointerdown", now, { once: true });
    window.addEventListener("keydown", now, { once: true });
    return () => {
      window.removeEventListener("pointerdown", now);
      window.removeEventListener("keydown", now);
    };
  }, [play, story.id]);
  /** Rises on cue, `at` milliseconds into the opening. */
  const cue = (at: number) => (still ? {} : { "data-cue": "", style: { "--at": `${at}ms` } as CSSProperties });
  const words = story.title.split(/\s+/);
  const titled = 2000 + words.length * 150;
  const [wholeSummary, setWholeSummary] = useState(false);
  const primaryRef = useRef<HTMLButtonElement>(null);

  // Focus the way in, so Enter or Space begins through the button itself
  // rather than a second global shortcut. A touch screen would only show a stray ring.
  useEffect(() => {
    if (window.matchMedia("(hover: hover)").matches) primaryRef.current?.focus({ preventScroll: true });
  }, []);

  const meta = [
    timePeriod ? say(timePeriod) : null,
    story.estimatedReadTimeMin ? say("{0} min", story.estimatedReadTimeMin) : null,
  ].filter(Boolean);

  return (
    <article
      className="on-dark relative h-full min-h-0 overflow-hidden bg-indigo-night text-ink"
      aria-labelledby="reader-title"
      data-opening={!play ? "held" : hurry ? "now" : quick ? "quick" : "slow"}
    >
      {cover ? (
        <TitleStage
          key={cover}
          src={cover}
          alt={coverAlt}
          color={empireColor}
          still={still}
          play={play}
          quick={quick}
          carried={carried}
          hurry={hurry}
          onError={onArtError}
        />
      ) : null}

      <StageContent narrow>
        <p className="hud-label flex flex-wrap items-center gap-x-3 gap-y-1.5" {...cue(1600)}>
          <span className="text-gold-ink">{say(empireName)}</span>
          {meta.map((item) => (
            <span key={item} className="flex items-center gap-3 text-ink-soft">
              <span className="size-1 rounded-full bg-tint/40" aria-hidden />
              {item}
            </span>
          ))}
        </p>

        <h1
          id="reader-title"
          className={cn(
            "text-title mt-4 text-balance sm:mt-5",
            "max-[420px]:text-[2.5rem]",
            "[@media(orientation:landscape)_and_(max-height:520px)]:mt-2 [@media(orientation:landscape)_and_(max-height:520px)]:text-[2.25rem]",
          )}
        >
          {words.map((word, i) => (
            <Fragment key={i}>
              {i ? " " : null}
              <span className="inline-block" {...cue(2000 + i * 150)}>
                {word}
              </span>
            </Fragment>
          ))}
        </h1>
        {story.subtitle ? (
          <p
            {...cue(titled + 150)}
            className={cn(
              "mt-4 max-w-[48ch] text-[1.1875rem] leading-snug text-pretty text-ink/90 sm:text-[1.375rem]",
              "[@media(orientation:landscape)_and_(max-height:520px)]:mt-2 [@media(orientation:landscape)_and_(max-height:520px)]:text-[1.0625rem]",
            )}
          >
            {story.subtitle}
          </p>
        ) : null}

        <div {...cue(titled + 500)} className={cn("mt-7 flex flex-col gap-3 min-[420px]:flex-row min-[420px]:flex-wrap sm:mt-9", "[@media(orientation:landscape)_and_(max-height:520px)]:mt-4")}>
          {resumePage ? (
            <>
              <button
                ref={primaryRef}
                type="button"
                onClick={() => onResume(resumePage)}
                className={buttonVariants({ variant: "primary", size: "lg" })}
              >
                <Play className="size-5 fill-current" aria-hidden />
                {say("Continue from part {0}", resumePage)}
              </button>
              <button type="button" onClick={onStart} className={glassOutline()}>
                {say("Start from the beginning")}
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
              {say("Begin reading")}
            </button>
          )}
          {onListen ? (
            <button type="button" className={glassOutline()} onClick={onListen}>
              <Headphones aria-hidden />
              {say("Listen to the story")}
              {listenMinutes ? <span className="font-normal opacity-80">{say("{0} min", listenMinutes)}</span> : null}
            </button>
          ) : null}
        </div>
        <p {...cue(titled + 700)} className="mt-3 hidden text-[0.95rem] text-ink-soft lg:block">{say("Space and the arrow keys turn the pages.")}</p>

        {bookmarkPages.length > 0 ? (
          <nav aria-label={say("Your bookmarks")} className="mt-6" {...cue(titled + 700)}>
            <p className="text-[0.95rem] font-semibold text-ink-soft">{say("Your bookmarks")}</p>
            <ul className="mt-2 flex flex-wrap gap-2">
              {bookmarkPages.map((page) => (
                <li key={page}>
                  <button type="button" onClick={() => onResume(page)} className={glassOutline("md")}>
                    <Bookmark aria-hidden />
                    {say("Part {0}", page)}
                  </button>
                </li>
              ))}
            </ul>
          </nav>
        ) : null}

        <div
          {...cue(titled + 900)}
          className={cn("mt-3 max-w-[62ch] md:mt-8 md:border-t md:border-tint/15 md:pt-6", "[@media(orientation:landscape)_and_(max-height:520px)]:mt-2")}
        >
          {story.summary ? (
            // On a phone the painting has the room until somebody asks for the summary.
            <p
              id="reader-summary"
              className={cn("text-[1.0625rem] leading-relaxed text-pretty text-ink-soft", wholeSummary ? "max-md:mt-2" : "line-clamp-3 max-md:hidden")}
            >
              {story.summary}
            </p>
          ) : null}
          <div className="flex flex-wrap items-center gap-x-6">
            {story.summary ? (
              <button
                type="button"
                aria-expanded={wholeSummary}
                aria-controls="reader-summary"
                onClick={() => setWholeSummary((v) => !v)}
                className={cn(buttonVariants({ variant: "link" }), "min-h-11 text-[0.95rem]", story.summary.length <= SHORT_SUMMARY && "md:hidden")}
              >
                {wholeSummary ? say("Show less") : say("More about this story")}
              </button>
            ) : null}
            <Link href="/disclaimer/" className={cn(buttonVariants({ variant: "link" }), "min-h-11 text-[0.95rem] md:hidden")}>
              {say("AI-written fiction")}
            </Link>
          </div>
        </div>
      </StageContent>
    </article>
  );
}

/** One page of the story; see the layout notes above SHEET. */
export function PageView({
  story,
  theme,
  empireColor,
  t,
  prefs,
  page,
  pageNumber,
  totalPages,
  onPrev,
  onNext,
  showAsk,
  onAsk,
  qaOpen,
  qaLauncherRef,
  onLook,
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
  /** The reader wants the picture up close. */
  onLook: (picture: Looking) => void;
}) {
  const say = useSay();
  const art = useArtFailure(page.imageUrl);
  const hasArt = Boolean(page.imageUrl && !art.failed);
  const alt = page.imageDescription || say("Illustration for page {0}", pageNumber);
  // One object per page: React rewrites the markup whenever this changes identity,
  // which would drop the reader's selection and the read-aloud highlight.
  const html = useMemo(() => ({ __html: renderStoryMarkdown(page.content || "") }), [page.content]);
  const isLast = pageNumber >= totalPages;
  const lookChip = (
    <LookChip
      className="absolute bottom-3 right-3 z-10"
      onClick={(e) => onLook({ src: page.imageUrl!, alt, from: e.currentTarget.parentElement!.getBoundingClientRect() })}
    />
  );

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
        faceClass(prefs),
        FONT_SIZE_CLASS[prefs.fontSize],
        // From xl the page fills the book area; it never floats in empty space.
        "sm:max-w-[calc(68ch+6rem)] xl:max-w-none",
        hasArt && "[@media(orientation:landscape)_and_(max-height:520px)]:max-w-none [@media(orientation:landscape)_and_(max-height:520px)]:flex-row @min-[70rem]:flex-row",
      )}
      aria-label={say("Part {0} of {1}", pageNumber, totalPages)}
    >
      {hasArt && (
        // xl: a banner across the top of the page (at most 40% of its height);
        // a wide book area (70rem+) or a short landscape phone: the left half.
        <div
          className={cn(
            "relative hidden min-w-0 overflow-hidden bg-paper xl:block xl:h-[42%] xl:shrink-0 @min-[70rem]:h-auto @min-[70rem]:flex-1",
            "[@media(orientation:landscape)_and_(max-height:520px)]:block [@media(orientation:landscape)_and_(max-height:520px)]:h-auto [@media(orientation:landscape)_and_(max-height:520px)]:max-w-[42%] [@media(orientation:landscape)_and_(max-height:520px)]:flex-1",
          )}
        >
          <StoryArt
            src={page.imageUrl!}
            alt={alt}
            sizes="(min-width: 1280px) 60vw, 42vw"
            className="object-cover object-[50%_25%]"
            onError={art.onError}
          />
          <Vignette />
          {lookChip}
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
          data-prose-view=""
          // Focusable, so the arrow keys can scroll it.
          tabIndex={0}
          role="group"
          aria-label={say("Story text")}
          className={cn(
            "min-h-0 flex-1 overflow-y-auto scrollbar-thin",
            // The shared thumb is white; on a light sheet it would vanish.
            !t.onDark && "[scrollbar-color:rgba(26,33,80,0.32)_transparent]",
          )}
        >
          <div
            className={cn(
              "mx-auto max-w-[68ch] px-5 pb-10 pt-5 sm:px-12 sm:pt-10 xl:px-10 xl:pt-12 3xl:px-16",
              "[@media(orientation:landscape)_and_(max-height:520px)]:pr-[max(1.5rem,env(safe-area-inset-right))] [@media(orientation:landscape)_and_(max-height:520px)]:pt-4",
              hasArt ? "[@media(orientation:landscape)_and_(max-height:520px)]:pl-6" : "[@media(orientation:landscape)_and_(max-height:520px)]:pl-[max(1.5rem,env(safe-area-inset-left))]",
              // The spread's text page runs to the screen edge; keep the right
              // margin clear for the floating Ask launcher.
              hasArt && "xl:pr-24 3xl:pr-24",
            )}
          >
            {hasArt ? (
              <div
                className={cn(
                  "relative mb-6 aspect-[3/4] max-h-[62svh] w-full overflow-hidden rounded-[var(--radius-card)] bg-paper shadow-lift sm:mb-8 xl:hidden",
                  "[@media(orientation:landscape)_and_(max-height:520px)]:hidden",
                )}
              >
                <span data-travel-plate="" className="absolute inset-0" aria-hidden />
                <StoryArt
                  src={page.imageUrl!}
                  alt={alt}
                  sizes="(min-width: 640px) 68ch, 100vw"
                  className="object-cover object-[50%_25%]"
                  onError={art.onError}
                />
                <Vignette />
                {lookChip}
              </div>
            ) : null}
            <div
              data-prose=""
              className={cn(
                "reader-story-prose",
                pageNumber === 1 && "reader-story-prose--opening",
                LINE_HEIGHT_CLASS[prefs.lineHeight],
              )}
              dangerouslySetInnerHTML={html}
            />
            {theme === "contrast" ? null : <OrnamentRule empireId={story.empireId} color={empireColor} onDark={t.onDark} />}
          </div>
        </div>

        {/* The bottom HUD. Dark glass in every theme, like the top bar.
            Three columns that grow to fit their content: Ask stays centred
            under the text while Previous and Next keep to the edges. */}
        <nav
          className={cn(
            "grid shrink-0 grid-cols-[minmax(max-content,1fr)_auto_minmax(max-content,1fr)] items-center gap-2 border-t px-3 py-3 font-sans sm:gap-3 sm:px-6",
            "[@media(orientation:landscape)_and_(max-height:520px)]:py-1.5 [@media(orientation:landscape)_and_(max-height:520px)]:pr-[max(1.5rem,env(safe-area-inset-right))]",
            hasArt ? "" : "[@media(orientation:landscape)_and_(max-height:520px)]:pl-[max(1.5rem,env(safe-area-inset-left))]",
            CHROME.bar,
            // Beats the sheet's navy ring (light themes), which would vanish on the dark bar.
            "[&_:focus-visible]:outline-gold-ink!",
          )}
          aria-label={say("Page navigation")}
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
            aria-label={pageNumber === 1 ? say("Back to the title page") : say("Previous page")}
          >
            <ArrowLeft aria-hidden />
            <span className={"hidden sm:inline [@media(orientation:landscape)_and_(max-height:520px)]:hidden!"}>{pageNumber === 1 ? say("Title page") : say("Previous")}</span>
          </button>

          {showAsk ? (
            <button
              ref={qaLauncherRef}
              type="button"
              onClick={onAsk}
              aria-expanded={qaOpen}
              aria-haspopup="dialog"
              aria-label={say("Ask about this story")}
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
              <span className={"sm:hidden [@media(orientation:landscape)_and_(max-height:520px)]:inline!"}>{say("Ask")}</span>
              <span className={"hidden whitespace-nowrap sm:inline [@media(orientation:landscape)_and_(max-height:520px)]:hidden!"}>{say("Ask about this story")}</span>
            </button>
          ) : (
            <span aria-hidden />
          )}

          <button
            type="button"
            onClick={onNext}
            className={cn(
              buttonVariants({ variant: "primary", size: "lg" }),
              "h-12 justify-self-end px-4 max-[389px]:px-3 max-[389px]:[&_svg]:hidden sm:h-14 sm:px-7",
              "[@media(orientation:landscape)_and_(max-height:520px)]:h-11",
            )}
          >
            {/* Short labels on phones keep Ask centred between the two edges. */}
            <span className={"sm:hidden [@media(orientation:landscape)_and_(max-height:520px)]:inline!"}>{isLast ? say("Finish") : say("Next")}</span>
            <span className={"hidden sm:inline [@media(orientation:landscape)_and_(max-height:520px)]:hidden!"}>{isLast ? say("Finish story") : say("Next page")}</span>
            <ArrowRight aria-hidden />
          </button>
        </nav>
      </div>
    </article>
  );
}

/** The end card. Finishing a story lights its lamp; the row shows the rest of the shelf. */
export function FinishView({
  story,
  empireName,
  empireHref,
  empireColor,
  empireArt,
  onReadAgain,
  onBack,
}: ReaderViewProps & { onReadAgain: () => void; onBack: () => void }) {
  const say = useSay();
  const lastArt = [...(story.pages || [])].reverse().find((p) => p.imageUrl);
  const src = lastArt?.imageUrl || empireArt || null;
  const art = useArtFailure(src);
  const finished = useReaderStore((s) => s.finishedStories);
  // Only what the empire page already cached: the end card adds no request.
  const shelf = useMemo(() => getCachedEmpireDetail(story.empireId)?.stories ?? [], [story.empireId]);
  const lit = shelf.filter((s) => s.id === story.id || finished.includes(s.id)).length;
  const at = shelf.findIndex((s) => s.id === story.id);
  const titled = useTitled();
  const next =
    [...shelf.slice(at + 1), ...shelf.slice(0, Math.max(0, at))].find((s) => !finished.includes(s.id)) ?? null;

  return (
    <article
      className="on-dark relative h-full min-h-0 overflow-hidden bg-indigo-night text-ink"
      aria-labelledby="reader-finished"
    >
      <StageBackdrop src={src && !art.failed ? src : null} alt="" color={empireColor} push={false} onError={art.onError} />
      {/* By day the painting has nothing over it, but on a phone the words stand where it is. */}
      <div className="absolute inset-0 hidden bg-[linear-gradient(180deg,transparent_8%,color-mix(in_srgb,var(--color-indigo-night)_88%,transparent)_38%,var(--color-indigo-night)_55%)] light:max-md:block" aria-hidden />

      {/* On wider screens by day the painting keeps the right side (StageBackdrop), so the words keep to the left. */}
      <div className="relative z-10 flex h-full flex-col overflow-y-auto scrollbar-thin light:md:w-[52%]">
        <div className="m-auto flex w-full max-w-[52rem] flex-col items-center px-5 py-20 text-center [@media(max-height:520px)]:py-14">
          <span className="relative grid size-40 place-items-center text-[#E08A3C] sm:size-52 [@media(max-height:520px)]:size-24" aria-hidden>
            <span className="absolute inset-[-60%] rounded-full bg-[radial-gradient(closest-side,rgba(255,182,39,0.5),rgba(255,120,40,0.14)_55%,transparent)] motion-safe:animate-[flame-catch_1400ms_var(--ease-page)_300ms_both]" />
            <svg viewBox="0 0 24 24" className="relative size-full overflow-visible">
              <path d="M3 14.500h18c-.5 4-4 6-9 6s-8.500-2-9-6Z" fill="currentColor" />
              <path d="M3 14.500h18c-.1.700-.3 1.400-.7 2H3.700c-.4-.600-.6-1.300-.7-2Z" fill="#FFC98A" />
              <g className="[transform-origin:12px_13px] motion-safe:animate-[flame-catch_1100ms_var(--ease-page)_300ms_both]">
                <g className="[transform-origin:12px_13px] motion-safe:animate-[flame-sway_2.600s_ease-in-out_1400ms_2]">
                  <path d="M12 13.500C8.200 11.500 8 7.500 12 1.500c4 6 3.800 10 0 12Z" fill="#FF8A1F" />
                  <path d="M12 13.200c-2.200-1.300-2.300-3.900 0-7.700 2.300 3.800 2.200 6.400 0 7.700Z" fill="#FFE08A" />
                </g>
              </g>
            </svg>
          </span>

          <h1 id="reader-finished" className="text-title mt-4 text-balance text-[clamp(2.5rem,1.6rem+4vw,6rem)]! light:md:text-[clamp(2.25rem,0.9rem+3vw,5rem)]!">
            {say("This lamp is yours")}
          </h1>
          {/* The lamps below show it; this says it to a screen reader. */}
          <p className="sr-only">
            {say("You finished {0}.", story.title)} {shelf.length ? say("{0} of {1} lamps are lit for the {2}.", lit, shelf.length, empireName) : null}
          </p>

          {shelf.length ? (
            <ul className="mt-5 flex max-w-[48rem] flex-wrap justify-center gap-1.5" aria-hidden>
              {shelf.map((s) => (
                <li key={s.id} className={s.id === story.id ? "scale-125 text-ink" : "text-tint/55"}>
                  <LampGlyph state={s.id === story.id || finished.includes(s.id) ? "lit" : "out"} className="size-7" />
                </li>
              ))}
            </ul>
          ) : null}

          <div className="mt-8 flex flex-col gap-3 min-[420px]:flex-row min-[420px]:flex-wrap min-[420px]:justify-center">
            {next ? (
              <Link href={`/empires/${story.empireId}/story/${next.id}/`} className={cn(buttonVariants({ variant: "primary", size: "lg" }), "h-auto min-h-14 max-w-full py-3 whitespace-normal")}>
                {say("Read {0}", titled(next).title)}
              </Link>
            ) : (
              <Link href="/" className={buttonVariants({ variant: "primary", size: "lg" })}>
                {say("Back to the map")}
              </Link>
            )}
            <Link href={empireHref} className={glassOutline()}>
              {say("Choose another story")}
            </Link>
          </div>
          <div className="mt-3 flex flex-wrap justify-center gap-3">
            <button type="button" onClick={onBack} className={glassOutline("md")}>
              <ArrowLeft aria-hidden />
              {say("Last page")}
            </button>
            <button type="button" onClick={onReadAgain} className={glassOutline("md")}>
              <RotateCcw aria-hidden />
              {say("Read it again")}
            </button>
          </div>
        </div>
      </div>
    </article>
  );
}
