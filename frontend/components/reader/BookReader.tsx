"use client";

import { useState, useCallback, useEffect, useRef, useMemo, useSyncExternalStore } from "react";
import { motion, AnimatePresence, MotionConfig, useReducedMotion, type PanInfo } from "framer-motion";
import {
  ArrowLeft,
  ChevronLeft,
  ChevronRight,
  Maximize,
  Minimize,
  Bookmark,
  BookOpen,
  Settings2,
  X,
} from "lucide-react";
import Link from "next/link";
import { Story } from "@/types";
import { useReaderStore } from "@/stores/readerStore";
import { useUiStore } from "@/stores/uiStore";
import { ReaderQaHelp } from "@/components/reader/ReaderQaHelp";
import { getOwlStrings } from "@/components/reader/owlStrings";
import { ReaderSettings } from "@/components/reader/ReaderSettings";
import { TitleView, FinishView, PageView, type ReaderViewProps } from "@/components/reader/ReaderViews";
import { CHROME, READER_THEMES } from "@/components/reader/readerTheme";
import { fireConfetti } from "@/components/reader/Confetti";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { buttonVariants } from "@/components/ui/button";
import { empires } from "@/lib/empires";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";

export type ReaderView = "title" | "reading" | "finished";

interface BookReaderProps {
  story: Story;
  /** 0-based page to open on. */
  initialPage?: number;
  initialView?: ReaderView;
  /**
   * Page-aware Ask starters for a 1-based page. Defaults to the reader-qa
   * starters endpoint; injectable so previews and tests can run without auth.
   */
  fetchStarters?: (storyId: string, page: number) => Promise<string[]>;
}

const fetchStartersFromApi = (storyId: string, page: number) =>
  api.getReaderQaStarters(storyId, page).then((res) => res.starters ?? []);

/** A passage highlighted in the current page's prose, and where to show the chip. */
type SelectionChip = { text: string; x: number; y: number };

const SWIPE_THRESHOLD = 80;

function useMediaQuery(query: string): boolean {
  return useSyncExternalStore(
    (onChange) => {
      const mq = window.matchMedia(query);
      mq.addEventListener("change", onChange);
      return () => mq.removeEventListener("change", onChange);
    },
    () => window.matchMedia(query).matches,
    () => false,
  );
}

/** Tailwind's lg breakpoint (64rem): from here Ask is a floating launcher bubble. */
const DESKTOP_QUERY = "(min-width: 64rem)";

/**
 * Page turns slide and fade; moving between the title card, the pages and the
 * end card dissolves instead. With mode="wait" exit and enter run back to
 * back, so the exit stays short. Reduced motion swaps instantly.
 */
type TurnCustom = { dir: number; dissolve: boolean; reduce: boolean };
const EASE_PAGE = [0.22, 1, 0.36, 1] as const;
const pageTurn = {
  enter: ({ dir, dissolve }: TurnCustom) => (dissolve ? { opacity: 0, scale: 1.015, x: 0 } : { opacity: 0, x: dir * 28, scale: 1 }),
  center: ({ dissolve, reduce }: TurnCustom) => ({
    opacity: 1,
    x: 0,
    scale: 1,
    transition: { duration: reduce ? 0 : dissolve ? 0.45 : 0.34, ease: EASE_PAGE },
  }),
  exit: ({ dir, dissolve, reduce }: TurnCustom) => ({
    opacity: 0,
    x: dissolve ? 0 : dir * -28,
    transition: { duration: reduce ? 0 : dissolve ? 0.28 : 0.18, ease: [0.4, 0, 1, 1] as const },
  }),
};

export default function BookReader({
  story,
  initialPage = 0,
  initialView = "title",
  fetchStarters = fetchStartersFromApi,
}: BookReaderProps) {
  const pages = useMemo(() => story.pages || [], [story.pages]);
  const totalPages = pages.length;
  const [view, setView] = useState<ReaderView>(initialView);
  const [currentPage, setCurrentPage] = useState(() => Math.min(Math.max(0, initialPage), Math.max(0, totalPages - 1)));
  const [direction, setDirection] = useState(0);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [qaOpen, setQaOpen] = useState(false);
  const reduceMotion = useReducedMotion() ?? false;
  const containerRef = useRef<HTMLDivElement>(null);
  const settingsButtonRef = useRef<HTMLButtonElement>(null);
  const qaLauncherRef = useRef<HTMLButtonElement>(null);
  const wasQaOpen = useRef(false);
  // Starters are fetched only once the reader has opened Ask this session.
  const [qaUsed, setQaUsed] = useState(false);
  const [starterCache, setStarterCache] = useState<Record<string, string[]>>({});
  const startersInFlight = useRef(new Set<string>());
  const [selectionChip, setSelectionChip] = useState<SelectionChip | null>(null);
  const [attachedSelection, setAttachedSelection] = useState<string | null>(null);

  const {
    fontSize,
    lineHeight,
    theme,
    setPage: savePage,
    setProgress: saveProgress,
    setFontSize,
    setLineHeight,
    setTheme,
    toggleBookmark,
    bookmarks,
    markFinished,
    progress,
  } = useReaderStore();

  const recordStoryFinished = useUiStore((s) => s.recordStoryFinished);
  const unlockAchievement = useUiStore((s) => s.unlockAchievement);

  // Swipe only on touch screens, so desktop readers can still select text.
  const coarsePointer = useMediaQuery("(pointer: coarse)");
  const desktop = useMediaQuery(DESKTOP_QUERY);

  const storyId = story.id || "";
  const empire = empires.find((e) => e.id === story.empireId);
  const empireName = empire?.name || "the empire";
  const empireHref = `/empires/${story.empireId}/`;
  const isBookmarked = view === "reading" && (bookmarks[storyId] || []).includes(currentPage);
  const t = READER_THEMES[theme] ?? READER_THEMES.night;
  const resumePage = progress[storyId]?.page ?? 0;

  useEffect(() => {
    if (view !== "reading") return;
    savePage(currentPage);
    if (storyId && totalPages > 0) saveProgress(storyId, currentPage + 1, totalPages);
  }, [view, currentPage, savePage, saveProgress, storyId, totalPages]);

  // Speculatively preload upcoming illustrated pages so page turns feel instant.
  useEffect(() => {
    if (typeof window === "undefined") return;
    const startIdx = view === "title" ? 0 : currentPage + 1;
    const candidates = pages.slice(startIdx, startIdx + 3);
    for (const p of candidates) {
      if (p?.imageUrl) {
        const img = new window.Image();
        img.src = p.imageUrl;
      }
    }
  }, [view, currentPage, pages]);

  useEffect(() => {
    const onChange = () => setIsFullscreen(Boolean(document.fullscreenElement));
    document.addEventListener("fullscreenchange", onChange);
    return () => document.removeEventListener("fullscreenchange", onChange);
  }, []);

  // Closing the Q&A panel hands focus back to the launcher that opened it.
  useEffect(() => {
    if (wasQaOpen.current && !qaOpen) qaLauncherRef.current?.focus({ preventScroll: true });
    wasQaOpen.current = qaOpen;
  }, [qaOpen]);

  const openQa = useCallback(() => {
    setQaUsed(true);
    setQaOpen(true);
  }, []);

  // The title page uses page 1's starters; reading uses the current page's.
  const starterPage = view === "reading" ? currentPage + 1 : 1;
  const starterKey = `${story.id}:${starterPage}`;
  useEffect(() => {
    if (!qaUsed || !story.id || starterCache[starterKey] || startersInFlight.current.has(starterKey)) return;
    startersInFlight.current.add(starterKey);
    fetchStarters(story.id, starterPage)
      .then((list) => {
        const clean = list.filter((item) => typeof item === "string" && item.trim().length > 0);
        setStarterCache((cache) => ({ ...cache, [starterKey]: clean }));
      })
      .catch(() => {
        // Starters are optional; the fallback chips stay. Allow a later retry.
      })
      .finally(() => startersInFlight.current.delete(starterKey));
  }, [qaUsed, story.id, starterKey, starterPage, starterCache, fetchStarters]);
  const pageStarters = starterCache[starterKey];

  // "Ask about this": follow text selections inside the current page's prose.
  useEffect(() => {
    let frame = 0;
    const update = () => {
      frame = 0;
      const sel = window.getSelection();
      if (!sel || sel.isCollapsed || sel.rangeCount === 0) {
        setSelectionChip(null);
        return;
      }
      const range = sel.getRangeAt(0);
      const node = range.commonAncestorContainer;
      const el = node instanceof Element ? node : node.parentElement;
      const prose = el?.closest(".reader-story-prose");
      const text = sel.toString().trim();
      if (!prose || !containerRef.current?.contains(prose) || !text) {
        setSelectionChip(null);
        return;
      }
      const rects = range.getClientRects();
      const last = rects[rects.length - 1] ?? range.getBoundingClientRect();
      const chipW = 180;
      const chipH = 48;
      const x = Math.min(Math.max(8, last.right - chipW / 2), window.innerWidth - chipW - 8);
      // Below the end of the selection; flip above when it would leave the screen.
      const below = last.bottom + 10;
      const y = below + chipH > window.innerHeight - 8 ? Math.max(8, last.top - chipH - 10) : below;
      setSelectionChip({ text, x, y });
    };
    const schedule = () => {
      if (!frame) frame = requestAnimationFrame(update);
    };
    const hide = () => setSelectionChip(null);
    document.addEventListener("selectionchange", schedule);
    // Any scroll moves the selection out from under the chip.
    document.addEventListener("scroll", hide, true);
    window.addEventListener("resize", hide);
    return () => {
      if (frame) cancelAnimationFrame(frame);
      document.removeEventListener("selectionchange", schedule);
      document.removeEventListener("scroll", hide, true);
      window.removeEventListener("resize", hide);
    };
  }, []);

  const askAboutSelection = () => {
    if (!selectionChip) return;
    setAttachedSelection(selectionChip.text);
    setSelectionChip(null);
    openQa();
  };

  const openAt = useCallback((page: number) => {
    setDirection(1);
    setCurrentPage(page);
    setView("reading");
  }, []);

  const goNext = useCallback(() => {
    setSelectionChip(null);
    if (view === "title") {
      openAt(currentPage);
      return;
    }
    if (view !== "reading") return;
    if (currentPage >= totalPages - 1) {
      if (totalPages > 0) {
        markFinished(storyId);
        recordStoryFinished(storyId);
        unlockAchievement("first-story-finished");
        fireConfetti();
        setDirection(1);
        setView("finished");
      }
      return;
    }
    setDirection(1);
    setCurrentPage((p) => p + 1);
  }, [view, currentPage, totalPages, openAt, markFinished, storyId, recordStoryFinished, unlockAchievement]);

  const goPrev = useCallback(() => {
    setSelectionChip(null);
    setDirection(-1);
    if (view === "finished") {
      setView("reading");
    } else if (view === "reading") {
      if (currentPage > 0) setCurrentPage((p) => p - 1);
      else setView("title");
    }
  }, [view, currentPage]);

  useEffect(() => {
    const handleKey = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target?.closest("[data-reader-qa='true']")) return;
      if (e.key === "Escape") setSelectionChip(null);

      const isTyping =
        target instanceof HTMLInputElement ||
        target instanceof HTMLTextAreaElement ||
        target instanceof HTMLSelectElement ||
        target?.isContentEditable;
      if (isTyping) return;
      // Space on a focused control must activate that control, not turn the page.
      if (e.key === " " && target?.closest("button, a, [role='button']")) return;

      if (e.key === "ArrowRight" || e.key === " ") {
        e.preventDefault();
        goNext();
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        goPrev();
      }
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [goNext, goPrev]);

  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      containerRef.current?.requestFullscreen().catch(() => setIsFullscreen(false));
    } else {
      document.exitFullscreen().catch(() => undefined);
    }
  };

  const handleDragEnd = (_e: unknown, info: PanInfo) => {
    if (info.offset.x < -SWIPE_THRESHOLD) goNext();
    else if (info.offset.x > SWIPE_THRESHOLD) goPrev();
  };

  const closeSettings = useCallback(() => setSettingsOpen(false), []);

  // Which kind of change the next transition is: a page turn slides, a move
  // between the title card, the pages and the end card dissolves. Derived
  // during render (React's "storing information from previous renders").
  const motionKey = view === "reading" ? `page-${currentPage}` : view;
  const [lastMotionKey, setLastMotionKey] = useState(motionKey);
  const [dissolve, setDissolve] = useState(false);
  // The layout (overlaid HUD, no gutters) follows the view on screen, which
  // trails `view` until the outgoing card has faded; switching it early would
  // shove the fading card down mid-dissolve.
  const [shownView, setShownView] = useState(view);
  if (motionKey !== lastMotionKey) {
    setLastMotionKey(motionKey);
    setDissolve(!motionKey.startsWith("page-") || !lastMotionKey.startsWith("page-"));
  }

  const currentPageData = pages[currentPage];

  if (!currentPageData) {
    return (
      <div className="on-dark flex h-full min-h-0 items-center justify-center bg-[#060608] px-6 text-[#F4EFE6]">
        <div className="max-w-sm text-center">
          <BookOpen className="mx-auto mb-4 size-10 text-[#BDB7AB]" aria-hidden />
          <p className="font-display text-[1.375rem] font-semibold">This story has no pages yet</p>
          <p className="mt-2 text-[1.0625rem] text-[#BDB7AB]">Try another story from the {empireName}.</p>
          <Link href={empireHref} className={cn(buttonVariants({ variant: "primary", size: "md" }), "mt-6")}>
            Back to the {empireName}
          </Link>
        </div>
      </div>
    );
  }

  // The title and end cards run full-bleed under a see-through HUD; pages get
  // the solid glass bar so the text never sits under chrome.
  const stage = shownView !== "reading";
  const progressValue = view === "title" ? 0 : view === "finished" ? totalPages : currentPage + 1;
  const progressPercent = totalPages > 0 ? (progressValue / totalPages) * 100 : 0;
  const statusLabel =
    view === "title"
      ? `${totalPages} pages`
      : view === "finished"
        ? "Finished"
        : `Page ${currentPage + 1} of ${totalPages}`;
  const pad = (n: number) => String(n).padStart(2, "0");
  const iconButton = cn(buttonVariants({ variant: "ghost", size: "icon" }), CHROME.ghost, "[&_svg]:size-5");

  const viewProps: ReaderViewProps = {
    story,
    t,
    theme,
    fontSize,
    lineHeight,
    empireName,
    empireHref,
    timePeriod: empire?.timePeriod,
    empireColor: empire?.color,
    empireArt: empire?.imageUrl,
  };

  return (
    <MotionConfig reducedMotion="user">
      <div
        ref={containerRef}
        className={cn("on-dark relative flex h-full min-h-0 w-full flex-col overflow-hidden text-[#F4EFE6]", t.ground)}
      >
        <header
          className={cn(
            "z-30 shrink-0",
            stage
              ? "on-dark absolute inset-x-0 top-0 bg-[linear-gradient(180deg,rgba(6,6,8,0.8),rgba(6,6,8,0.35)_70%,transparent)] text-[#F4EFE6]"
              : cn("relative border-b", CHROME.bar),
          )}
        >
          <div className="flex h-14 items-center gap-1 px-1.5 sm:gap-2 sm:px-3 [@media(orientation:landscape)_and_(max-height:520px)]:h-12">
            <Link
              href={empireHref}
              className={cn(iconButton, "lg:w-auto lg:gap-2 lg:px-3")}
              aria-label={`Back to the ${empireName}`}
            >
              <ArrowLeft aria-hidden />
              <span className="hidden text-[0.95rem] font-semibold lg:inline">{empireName}</span>
            </Link>
            <span className="hidden h-6 w-px shrink-0 bg-white/15 lg:block" aria-hidden />
            <div className="min-w-0 flex-1 px-1 lg:px-2">
              {/* The cards carry the title themselves; the HUD keeps only the counter. */}
              <p
                className={cn(
                  "truncate font-display text-[1.0625rem] font-semibold leading-tight tracking-[-0.01em] sm:text-[1.15rem]",
                  stage && "sr-only",
                )}
              >
                {story.title}
              </p>
              <p className="hud-label mt-0.5 truncate tabular-nums text-[#BDB7AB]" aria-hidden>
                {view === "reading" ? (
                  <>
                    <span className="text-turmeric">{pad(currentPage + 1)}</span> / {pad(totalPages)}
                  </>
                ) : view === "finished" ? (
                  "The end"
                ) : (
                  `${pad(totalPages)} pages`
                )}
              </p>
              <p className="sr-only" aria-live="polite">
                {statusLabel}
              </p>
            </div>
            <Link
              href="/disclaimer/"
              className={cn(
                "hidden min-h-11 shrink-0 items-center rounded-full px-3.5 text-sm font-semibold transition-colors md:inline-flex",
                CHROME.outline,
              )}
              aria-label="This story is AI-generated fiction. Read the disclaimer."
            >
              AI fiction
            </Link>
            <button
              ref={settingsButtonRef}
              type="button"
              onClick={() => setSettingsOpen((v) => !v)}
              className={cn(iconButton, settingsOpen && "bg-white/10")}
              aria-label="Reading settings"
              aria-haspopup="dialog"
              aria-expanded={settingsOpen}
            >
              <Settings2 aria-hidden />
            </button>
            <button
              type="button"
              onClick={() => toggleBookmark(storyId, currentPage)}
              disabled={view !== "reading"}
              className={iconButton}
              aria-label={isBookmarked ? `Remove bookmark from page ${currentPage + 1}` : `Bookmark page ${currentPage + 1}`}
              aria-pressed={isBookmarked}
            >
              <Bookmark aria-hidden className={cn(isBookmarked && "fill-turmeric text-turmeric")} />
            </button>
            <button
              type="button"
              onClick={toggleFullscreen}
              className={cn(iconButton, "hidden sm:inline-flex")}
              aria-label={isFullscreen ? "Exit full screen" : "Full screen"}
              aria-pressed={isFullscreen}
            >
              {isFullscreen ? <Minimize aria-hidden /> : <Maximize aria-hidden />}
            </button>
          </div>

          <div
            className={cn("absolute inset-x-0 -bottom-px h-[2px] bg-white/10", stage && "opacity-0")}
            role="progressbar"
            aria-label="Reading progress"
            aria-valuemin={0}
            aria-valuemax={totalPages}
            aria-valuenow={progressValue}
            aria-valuetext={view === "title" ? "Not started" : view === "finished" ? "Finished" : statusLabel}
          >
            <div
              className="h-full rounded-r-full bg-turmeric shadow-[0_0_12px_rgba(242,180,65,0.55)] transition-[width] duration-500 ease-page"
              style={{ width: `${progressPercent}%` }}
            />
          </div>

          <AnimatePresence>
            {settingsOpen && (
              <ReaderSettings
                theme={theme}
                fontSize={fontSize}
                lineHeight={lineHeight}
                setTheme={setTheme}
                setFontSize={setFontSize}
                setLineHeight={setLineHeight}
                onClose={closeSettings}
                triggerRef={settingsButtonRef}
              />
            )}
          </AnimatePresence>
        </header>

        <div className="flex min-h-0 flex-1">
          <div
            className={cn(
              "@container relative min-h-0 min-w-0 flex-1",
              !stage && "sm:p-4 lg:px-20 lg:py-6 xl:p-6 [@media(orientation:landscape)_and_(max-height:520px)]:p-0",
            )}
          >
            <AnimatePresence
              mode="wait"
              initial={false}
              custom={{ dir: direction, dissolve, reduce: reduceMotion }}
              onExitComplete={() => setShownView(view)}
            >
              <motion.div
                key={motionKey}
                custom={{ dir: direction, dissolve, reduce: reduceMotion }}
                variants={pageTurn}
                initial="enter"
                animate="center"
                exit="exit"
                drag={coarsePointer ? "x" : false}
                dragDirectionLock
                dragConstraints={{ left: 0, right: 0 }}
                dragElastic={0.2}
                dragSnapToOrigin
                onDragEnd={handleDragEnd}
                className="h-full min-h-0"
              >
                {view === "title" ? (
                  <TitleView
                    {...viewProps}
                    resumePage={resumePage > 1 && resumePage < totalPages ? resumePage : null}
                    bookmarkPages={[...(bookmarks[storyId] || [])].sort((a, b) => a - b).map((p) => p + 1)}
                    onStart={() => openAt(0)}
                    onResume={(page) => openAt(page - 1)}
                  />
                ) : view === "finished" ? (
                  <FinishView
                    {...viewProps}
                    onReadAgain={() => {
                      setDirection(-1);
                      setCurrentPage(0);
                      setView("title");
                    }}
                    onBack={goPrev}
                  />
                ) : (
                  <PageView
                    {...viewProps}
                    page={currentPageData}
                    pageNumber={currentPage + 1}
                    totalPages={totalPages}
                    onPrev={goPrev}
                    onNext={goNext}
                    showAsk={!desktop}
                    onAsk={openQa}
                    qaOpen={qaOpen}
                    qaLauncherRef={qaLauncherRef}
                  />
                )}
              </motion.div>
            </AnimatePresence>

            {view === "reading" && (
              <>
                <EdgeZone side="left" onClick={goPrev} />
                <EdgeZone side="right" onClick={goNext} />
              </>
            )}
          </div>

          <ReaderQaHelp
            story={story}
            currentPageNumber={currentPage + 1}
            theme={theme}
            open={qaOpen}
            onOpenChange={setQaOpen}
            variant={desktop ? "window" : "sheet"}
            starters={pageStarters}
            selection={attachedSelection}
            onSelectionClear={() => setAttachedSelection(null)}
          />
          {desktop && (
            // Chat-widget launcher. It sits in the page's right margin above the
            // nav row (the text page reserves room for it), so it never covers
            // Next or the text.
            <button
              ref={qaLauncherRef}
              type="button"
              onClick={() => {
                setQaUsed(true);
                setQaOpen((v) => !v);
              }}
              aria-expanded={qaOpen}
              aria-haspopup="dialog"
              aria-label={qaOpen ? "Close questions" : "Ask about this story"}
              className={cn(
                "fixed bottom-[7.5rem] right-6 z-[70] flex h-[5.25rem] w-14 flex-col items-center justify-center gap-1 rounded-full font-sans text-sm font-semibold shadow-float transition-colors",
                CHROME.launcher,
              )}
            >
              <span className={cn("grid size-10 place-items-center rounded-full", CHROME.owlDisc)} aria-hidden>
                {qaOpen ? (
                  <X className="size-5 text-[#1A2150]" />
                ) : (
                  <StoryOwl size={30} crown={false} pose="think" animate={false} />
                )}
              </span>
              {qaOpen ? "Close" : "Ask"}
            </button>
          )}
          {selectionChip && view === "reading" && (
            <button
              type="button"
              // Keep the selection alive: a normal mousedown would collapse it before click.
              onPointerDown={(e) => e.preventDefault()}
              onClick={askAboutSelection}
              className={cn(
                "fixed z-[75] inline-flex h-12 items-center gap-2 rounded-full pl-1 pr-4 font-sans text-[0.95rem] font-semibold shadow-float transition-colors",
                CHROME.launcher,
              )}
              style={{ left: selectionChip.x, top: selectionChip.y }}
            >
              <span className={cn("grid size-10 place-items-center rounded-full", CHROME.owlDisc)} aria-hidden>
                <StoryOwl size={28} crown={false} pose="think" animate={false} />
              </span>
              {getOwlStrings().askAboutSelection}
            </button>
          )}
        </div>
      </div>
    </MotionConfig>
  );
}

/**
 * Click zones in the gutters beside the page on desktop. Hidden from the tab
 * order and from assistive tech: the labelled buttons under the text do the
 * same job.
 */
function EdgeZone({ side, onClick }: { side: "left" | "right"; onClick: () => void }) {
  const Icon = side === "left" ? ChevronLeft : ChevronRight;
  return (
    <button
      type="button"
      tabIndex={-1}
      aria-hidden
      onClick={onClick}
      className={cn(
        "group absolute inset-y-0 z-10 hidden w-16 cursor-pointer items-center justify-center lg:flex xl:w-6 xl:[&_svg]:size-5",
        side === "left" ? "left-0" : "right-0",
      )}
    >
      <Icon className="size-8 text-[#BDB7AB] opacity-0 transition-opacity duration-150 group-hover:opacity-70" />
    </button>
  );
}
