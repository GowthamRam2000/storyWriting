"use client";

import { useState, useCallback, useEffect, useRef, useMemo, useSyncExternalStore } from "react";
import { motion, AnimatePresence, MotionConfig, type PanInfo } from "framer-motion";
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
import { READER_THEMES } from "@/components/reader/readerTheme";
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

const pageTurn = {
  enter: (dir: number) => ({ opacity: 0, x: dir * 36 }),
  center: { opacity: 1, x: 0 },
  exit: (dir: number) => ({ opacity: 0, x: dir * -36 }),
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
  const t = READER_THEMES[theme] ?? READER_THEMES.palm;
  const resumePage = progress[storyId]?.page ?? 0;

  useEffect(() => {
    if (view !== "reading") return;
    savePage(currentPage);
    if (storyId && totalPages > 0) saveProgress(storyId, currentPage + 1, totalPages);
  }, [view, currentPage, savePage, saveProgress, storyId, totalPages]);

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

  const currentPageData = pages[currentPage];

  if (!currentPageData) {
    return (
      <div className={cn("flex h-full min-h-0 items-center justify-center px-6", t.ground, t.text, t.onDark && "on-dark")}>
        <div className="max-w-sm text-center">
          <BookOpen className={cn("mx-auto mb-4 size-10", t.soft)} aria-hidden />
          <p className="font-display text-[1.375rem] font-semibold">This story has no pages yet</p>
          <p className={cn("mt-2 text-[1.0625rem]", t.soft)}>Try another story from the {empireName}.</p>
          <Link href={empireHref} className={cn(buttonVariants({ variant: "primary", size: "md" }), "mt-6")}>
            Back to the {empireName}
          </Link>
        </div>
      </div>
    );
  }

  const progressValue = view === "title" ? 0 : view === "finished" ? totalPages : currentPage + 1;
  const progressPercent = totalPages > 0 ? (progressValue / totalPages) * 100 : 0;
  const statusLabel =
    view === "title"
      ? `${totalPages} pages`
      : view === "finished"
        ? "Finished"
        : `Page ${currentPage + 1} of ${totalPages}`;
  const iconButton = cn(buttonVariants({ variant: "ghost", size: "icon" }), t.ghost, "[&_svg]:size-5");

  const viewProps: ReaderViewProps = {
    story,
    t,
    theme,
    fontSize,
    lineHeight,
    empireName,
    empireHref,
    timePeriod: empire?.timePeriod,
  };

  return (
    <MotionConfig reducedMotion="user">
      <div
        ref={containerRef}
        className={cn("relative flex h-full min-h-0 w-full flex-col overflow-hidden", t.ground, t.text, t.onDark && "on-dark")}
      >
        <header className={cn("relative z-30 shrink-0 border-b", t.page, t.line)}>
          <div className="flex h-14 items-center gap-1 px-1.5 sm:gap-2 sm:px-3 [@media(orientation:landscape)_and_(max-height:520px)]:h-12">
            <Link
              href={empireHref}
              className={cn(iconButton, "lg:w-auto lg:gap-2 lg:px-3")}
              aria-label={`Back to the ${empireName}`}
            >
              <ArrowLeft aria-hidden />
              <span className="hidden text-[0.95rem] font-semibold lg:inline">{empireName}</span>
            </Link>
            <span className={cn("hidden h-6 w-px shrink-0 lg:block", t.onDark ? "bg-white/15" : "bg-ink/15")} aria-hidden />
            <div className="min-w-0 flex-1 px-1 lg:px-2">
              <p className="truncate font-display text-[1.0625rem] font-semibold leading-tight tracking-[-0.01em] sm:text-[1.15rem]">
                {story.title}
              </p>
              <p className={cn("truncate text-sm leading-tight", t.soft)} aria-live="polite">
                {statusLabel}
              </p>
            </div>
            <Link
              href="/disclaimer/"
              className={cn(
                "hidden shrink-0 items-center rounded-full border px-3 py-1 text-sm font-semibold transition-colors md:inline-flex",
                t.outline,
              )}
              aria-label="This story is AI-generated fiction. Read the disclaimer."
            >
              AI fiction
            </Link>
            <button
              ref={settingsButtonRef}
              type="button"
              onClick={() => setSettingsOpen((v) => !v)}
              className={cn(iconButton, settingsOpen && (t.onDark ? "bg-white/10" : "bg-black/[0.06]"))}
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
              <Bookmark
                aria-hidden
                className={cn(
                  isBookmarked && (t.onDark ? "fill-turmeric text-turmeric" : "fill-madder text-madder"),
                )}
              />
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
            className={cn("absolute inset-x-0 -bottom-px h-[3px]", t.track)}
            role="progressbar"
            aria-label="Reading progress"
            aria-valuemin={0}
            aria-valuemax={totalPages}
            aria-valuenow={progressValue}
            aria-valuetext={view === "title" ? "Not started" : view === "finished" ? "Finished" : statusLabel}
          >
            <div
              className="h-full rounded-r-full bg-turmeric transition-[width] duration-300 ease-out"
              style={{ width: `${progressPercent}%` }}
            />
          </div>

          <AnimatePresence>
            {settingsOpen && (
              <ReaderSettings
                t={t}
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
          <div className="@container relative min-h-0 min-w-0 flex-1 sm:p-4 lg:px-20 lg:py-6 xl:p-6 [@media(orientation:landscape)_and_(max-height:520px)]:p-0">
            <AnimatePresence mode="wait" initial={false} custom={direction}>
              <motion.div
                key={view === "reading" ? `page-${currentPage}` : view}
                custom={direction}
                variants={pageTurn}
                initial="enter"
                animate="center"
                exit="exit"
                transition={{ duration: 0.2, ease: [0.22, 1, 0.36, 1] }}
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
                <EdgeZone side="left" onClick={goPrev} onDark={t.onDark} />
                <EdgeZone side="right" onClick={goNext} onDark={t.onDark} />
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
                t.onDark
                  ? "border border-turmeric/80 bg-indigo-raised text-on-dark hover:bg-[#33408A]"
                  : "bg-indigo text-on-dark hover:bg-indigo-raised",
              )}
            >
              <span className="grid size-10 place-items-center rounded-full bg-palm-soft" aria-hidden>
                {qaOpen ? (
                  <X className="size-5 text-ink" />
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
                "fixed z-[75] inline-flex h-12 items-center gap-2 rounded-full border pl-1 pr-4 font-sans text-[0.95rem] font-semibold shadow-float transition-colors",
                t.onDark
                  ? "border-turmeric/80 bg-indigo-raised text-on-dark hover:bg-[#33408A]"
                  : "border-white/20 bg-indigo text-on-dark hover:bg-indigo-raised",
              )}
              style={{ left: selectionChip.x, top: selectionChip.y }}
            >
              <span className="grid size-10 place-items-center rounded-full bg-palm-soft" aria-hidden>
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
function EdgeZone({ side, onClick, onDark }: { side: "left" | "right"; onClick: () => void; onDark: boolean }) {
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
      <Icon
        className={cn(
          "size-8 opacity-0 transition-opacity duration-150 group-hover:opacity-70",
          onDark ? "text-on-dark-soft" : "text-ink-soft",
        )}
      />
    </button>
  );
}
