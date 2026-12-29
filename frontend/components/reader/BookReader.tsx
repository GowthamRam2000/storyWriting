"use client";

import { useState, useCallback, useEffect, useRef, useMemo } from "react";
import toast from "react-hot-toast";
import { motion, AnimatePresence, MotionConfig, useReducedMotion, type PanInfo } from "framer-motion";
import {
  ArrowLeft,
  ArrowRight,
  Square,
  ChevronLeft,
  ChevronRight,
  Maximize,
  Minimize,
  BookOpen,
  X,
} from "lucide-react";
import Link from "next/link";
import type { Story, StoryAudio } from "@/types";
import { useReaderStore } from "@/stores/readerStore";
import { useUiStore } from "@/stores/uiStore";
import { useAuthStore } from "@/stores/authStore";
import { ReaderQaHelp } from "@/components/reader/ReaderQaHelp";
import { owlStrings } from "@/components/reader/owlStrings";
import { ReaderSettings } from "@/components/reader/ReaderSettings";
import { TitleView, FinishView, PageView, type ReaderViewProps } from "@/components/reader/ReaderViews";
import { CHROME, READER_THEMES } from "@/components/reader/readerTheme";
import { PhoneBook, PhoneTrail } from "@/components/reader/PhoneBook";
import { PhoneFinish } from "@/components/reader/PhoneFinish";
import { BookSpread, type Board, type BookHandle } from "@/components/reader/BookSpread";
import { LookInside, type Looking } from "@/components/reader/LookInside";
import { HourArc } from "@/components/reader/HourArc";
import { ReadingRoom } from "@/components/reader/ReadingRoom";
import { ListenGlyph, RibbonGlyph, TextGlyph } from "@/components/icons/Glyphs";
import { LanguageButton } from "@/components/layout/LanguageButton";
import { ThemeButton } from "@/components/layout/ThemeButton";
import { useThemeStore } from "@/stores/themeStore";
import { ReadingGuide } from "@/components/reader/ReadingGuide";
import { Storytime, fittingTracks } from "./Storytime";
import { useReadAloud } from "@/hooks/useReadAloud";
import { useMediaQuery } from "@/hooks/useMediaQuery";
import { usePhone } from "@/hooks/usePhone";
import { useTravelStore } from "@/stores/travelStore";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { buttonVariants } from "@/components/ui/button";
import { empires } from "@/lib/empires";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { useLanguageStore, useSay } from "@/stores/languageStore";

export type ReaderView = "title" | "reading" | "finished";

interface BookReaderProps {
  story: Story;
  /** The story in English, when `story` is in another language. */
  english?: Story | null;
  /** 0-based page to open on. */
  initialPage?: number;
  initialView?: ReaderView;
  /** Open the questions straight away: the reader has just signed in to ask one. */
  initialAsk?: boolean;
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

/** Tailwind's lg breakpoint (64rem): from here Ask is a floating launcher bubble. */
const DESKTOP_QUERY = "(min-width: 64rem)";
/** Room for two facing pages of readable text. */
const BOOK_QUERY = "(min-width: 70rem) and (min-height: 36rem)";
/** Long enough for a leaf to land before the voice goes on. */
const SETTLE_MS = 950;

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
  english,
  initialPage = 0,
  initialView = "title",
  initialAsk = false,
  fetchStarters = fetchStartersFromApi,
}: BookReaderProps) {
  const say = useSay();
  const pages = useMemo(() => story.pages || [], [story.pages]);
  const totalPages = pages.length;
  const [view, setView] = useState<ReaderView>(initialView);
  const [currentPage, setCurrentPage] = useState(() => Math.min(Math.max(0, initialPage), Math.max(0, totalPages - 1)));
  const [direction, setDirection] = useState(0);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [looking, setLooking] = useState<Looking | null>(null);
  const [qaOpen, setQaOpen] = useState(initialAsk);
  const deviceReducesMotion = useReducedMotion() ?? false;
  const containerRef = useRef<HTMLDivElement>(null);
  const settingsButtonRef = useRef<HTMLButtonElement>(null);
  const qaLauncherRef = useRef<HTMLButtonElement>(null);
  const wasQaOpen = useRef(false);
  // Starters are fetched only once the reader has opened Ask this session.
  const [qaUsed, setQaUsed] = useState(initialAsk);
  const [starterCache, setStarterCache] = useState<Record<string, string[]>>({});
  const startersInFlight = useRef(new Set<string>());
  const [selectionChip, setSelectionChip] = useState<SelectionChip | null>(null);
  const [attachedSelection, setAttachedSelection] = useState<string | null>(null);

  const {
    fontSize,
    lineHeight,
    typeface,
    letterSpacing,
    guide,
    still,
    pageSound,
    voiceRate,
    theme: chosenTheme,
    setPage: savePage,
    setProgress: saveProgress,
    setPrefs,
    setTheme,
    toggleBookmark,
    bookmarks,
    markFinished,
    progress,
    layout,
    setLayout,
    setLastRead,
  } = useReaderStore();

  const light = useThemeStore((s) => s.theme === "light");
  const theme = chosenTheme ?? (light ? "palm" : "night");

  const recordStoryFinished = useUiStore((s) => s.recordStoryFinished);
  const unlockAchievement = useUiStore((s) => s.unlockAchievement);

  // Swipe only on touch screens, so desktop readers can still select text.
  const coarsePointer = useMediaQuery("(pointer: coarse)");
  const desktop = useMediaQuery(DESKTOP_QUERY);
  const phone = usePhone();
  const roomy = useMediaQuery(BOOK_QUERY);
  const asBook = roomy && layout === "book";
  const bookRef = useRef<BookHandle>(null);
  const [withinPage, setWithinPage] = useState(0);
  /** Phones: a painting stands behind the top bar. */
  const [overScene, setOverScene] = useState(false);
  /** This reading was the one that finished the story. */
  const [fresh, setFresh] = useState(false);
  // Turning back from the ending reopens the book where it was closed.
  const [fromEnd, setFromEnd] = useState(false);
  // The board the book opens from next; cleared once open, so changing the layout does not replay it.
  const [openFrom, setOpenFrom] = useState<Board | null>("front");
  const prefs = useMemo(
    () => ({ fontSize, lineHeight, typeface, letterSpacing }),
    [fontSize, lineHeight, typeface, letterSpacing],
  );
  const reduceMotion = deviceReducesMotion || still;
  const arrive = useTravelStore((s) => s.arrive);
  useEffect(() => arrive(), [arrive]);

  const storyId = story.id || "";
  const [narration, setNarration] = useState<StoryAudio>({});
  const recording = narration[useLanguageStore((s) => s.language)] ?? narration.en ?? narration.ta;
  const voiced = !!recording;
  const [listening, setListening] = useState(false);
  useEffect(() => {
    if (!storyId) return;
    let live = true;
    // Without a narration the Listen button falls back to the device's own voice.
    api.getStoryAudio(storyId).then((tracks) => live && setNarration(fittingTracks(story, tracks))).catch(() => {});
    return () => {
      live = false;
    };
  }, [storyId, story]);
  const empire = empires.find((e) => e.id === story.empireId);
  const empireName = empire?.name || "the empire";
  const empireHref = `/empires/${story.empireId}/`;
  const isBookmarked = view === "reading" && (bookmarks[storyId] || []).includes(currentPage);
  const t = READER_THEMES[theme] ?? READER_THEMES.night;
  const resumePage = progress[storyId]?.page ?? 0;

  useEffect(() => {
    if (view === "reading" && storyId) setLastRead({ storyId, empireId: story.empireId, title: story.title });
  }, [view, storyId, story.empireId, story.title, setLastRead]);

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

  const signedIn = useAuthStore((s) => s.user !== null);
  // The title page uses page 1's starters; reading uses the current page's.
  const starterPage = view === "reading" ? currentPage + 1 : 1;
  const starterKey = `${story.id}:${starterPage}`;
  useEffect(() => {
    if (!qaUsed || !signedIn || !story.id || starterCache[starterKey] || startersInFlight.current.has(starterKey)) return;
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
  }, [qaUsed, signedIn, story.id, starterKey, starterPage, starterCache, fetchStarters]);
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
    setOpenFrom("front");
    setView("reading");
  }, []);

  const recordFinish = useCallback(() => {
    setFresh(!useReaderStore.getState().finishedStories.includes(storyId));
    markFinished(storyId);
    recordStoryFinished(storyId);
    unlockAchievement("first-story-finished");
  }, [markFinished, storyId, recordStoryFinished, unlockAchievement]);
  const heardPart = useCallback(
    (page: number) => saveProgress(storyId, page + 1, totalPages),
    [saveProgress, storyId, totalPages],
  );

  const goNext = useCallback(() => {
    setSelectionChip(null);
    if (view === "title") {
      openAt(currentPage);
      return;
    }
    if (view !== "reading") return;
    // The book turns its own leaves until this story page runs out.
    if (bookRef.current?.turn(1)) return;
    if (currentPage >= totalPages - 1) {
      if (totalPages > 0) {
        recordFinish();
        const finish = () => {
          setDirection(1);
          setView("finished");
        };
        if (bookRef.current) bookRef.current.close("back", finish);
        else finish();
      }
      return;
    }
    setDirection(1);
    setCurrentPage((p) => p + 1);
  }, [view, currentPage, totalPages, openAt, recordFinish]);

  const goPrev = useCallback(() => {
    setSelectionChip(null);
    if (view === "reading" && bookRef.current?.turn(-1)) return;
    setDirection(-1);
    setFromEnd(view === "finished");
    if (view === "finished") {
      setOpenFrom("back");
      setView("reading");
    } else if (view === "reading") {
      if (currentPage > 0) setCurrentPage((p) => p - 1);
      else if (bookRef.current) bookRef.current.close("front", () => setView("title"));
      else setView("title");
    }
  }, [view, currentPage]);

  const aloud = useReadAloud({
    getPage: () => {
      const prose = containerRef.current?.querySelector<HTMLElement>("[data-prose]");
      const box = prose?.closest<HTMLElement>("[data-prose-view]");
      return prose && box ? { prose, view: box } : null;
    },
    rate: voiceRate,
    onReach: (range) => {
      if (bookRef.current) return bookRef.current.reach(range);
      const box = containerRef.current?.querySelector<HTMLElement>("[data-prose-view]");
      if (!box) return;
      const at = range.getBoundingClientRect();
      const seen = box.getBoundingClientRect();
      if (at.top > seen.top + 24 && at.bottom < seen.bottom - 72) return;
      box.scrollBy({ top: at.top - seen.top - seen.height * 0.3, behavior: reduceMotion ? "auto" : "smooth" });
    },
    onPageEnd: () => {
      // The ending is the reader's to open, so the voice stops on the last page.
      if (currentPage >= totalPages - 1) return false;
      goNext();
      return true;
    },
    onError: () => toast.error(say("This device couldn't start its reading voice. Check that a voice is installed, then try again.")),
  });
  const { reading: isAloud, resync, stop: stopAloud } = aloud;

  // Whatever moves the page (the voice reaching its end, a key, the arc), reading goes on from there.
  const [aloudPage, setAloudPage] = useState(currentPage);
  useEffect(() => {
    if (aloudPage === currentPage) return;
    // eslint-disable-next-line react-hooks/set-state-in-effect -- remembers the page the voice was last pointed at
    setAloudPage(currentPage);
    if (isAloud && view === "reading") resync(SETTLE_MS);
  }, [aloudPage, currentPage, isAloud, view, resync]);
  useEffect(() => {
    if (view !== "reading") stopAloud();
  }, [view, stopAloud]);

  const turnByHand = useCallback(
    (go: () => void) => {
      go();
      if (isAloud) resync(SETTLE_MS);
    },
    [isAloud, resync],
  );
  const handNext = useCallback(() => turnByHand(goNext), [turnByHand, goNext]);
  const handPrev = useCallback(() => turnByHand(goPrev), [turnByHand, goPrev]);

  const pulled = (dir: 1 | -1, page: number | null) => {
    if (page === null) return dir === 1 ? handNext() : handPrev();
    setSelectionChip(null);
    setDirection(dir);
    setFromEnd(false);
    setCurrentPage(page);
    if (isAloud) resync(SETTLE_MS / 3);
  };

  useEffect(() => {
    const handleKey = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target?.closest("[data-reader-qa='true'], dialog")) return;
      if (e.key === "Escape") setSelectionChip(null);

      const isTyping =
        target instanceof HTMLInputElement ||
        target instanceof HTMLTextAreaElement ||
        target instanceof HTMLSelectElement ||
        target?.isContentEditable;
      if (isTyping) return;
      // Space on a focused control must activate that control, not turn the page.
      if (e.key === " " && target?.closest("button, a, [role='button']")) return;

      if (e.key === "ArrowRight" || e.key === "PageDown" || e.key === " ") {
        e.preventDefault();
        handNext();
      } else if (e.key === "ArrowLeft" || e.key === "PageUp") {
        e.preventDefault();
        handPrev();
      }
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [handNext, handPrev]);

  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      containerRef.current?.requestFullscreen().catch(() => setIsFullscreen(false));
    } else {
      document.exitFullscreen().catch(() => undefined);
    }
  };

  const handleDragEnd = (_e: unknown, info: PanInfo) => {
    if (info.offset.x < -SWIPE_THRESHOLD) handNext();
    else if (info.offset.x > SWIPE_THRESHOLD) handPrev();
  };

  // On a phone the bars get out of the way of the words: down the page they
  // leave, and a scroll back up, a tap or the end of the page returns them.
  const [barsAway, setBarsAway] = useState(false);
  useEffect(() => {
    const box = containerRef.current;
    if (!phone || !box) return;
    let last = 0;
    const onScroll = (e: Event) => {
      const el = e.target as HTMLElement;
      if (!el.matches?.("[data-prose-view]")) return;
      const y = el.scrollTop;
      box.style.setProperty("--read", String(Math.min(1, y / Math.max(1, el.scrollHeight - el.clientHeight - 24))));
      const atEdge = y < 48 || el.scrollHeight - y - el.clientHeight < 96;
      if (atEdge) setBarsAway(false);
      else if (Math.abs(y - last) < 8) return;
      else setBarsAway(y > last);
      last = y;
    };
    const onTap = (e: MouseEvent) => {
      const el = e.target as HTMLElement;
      if (!el.closest("[data-prose-view]") || el.closest("a, button") || window.getSelection()?.toString()) return;
      setBarsAway((away) => !away);
    };
    box.addEventListener("scroll", onScroll, true);
    box.addEventListener("click", onTap);
    return () => {
      box.removeEventListener("scroll", onScroll, true);
      box.removeEventListener("click", onTap);
    };
  }, [phone]);
  // A new page starts with its bars showing.
  const [barsPage, setBarsPage] = useState(currentPage);
  if (barsPage !== currentPage) {
    setBarsPage(currentPage);
    setBarsAway(false);
  }
  useEffect(() => containerRef.current?.style.setProperty("--read", "0"), [currentPage]);
  const away = phone && barsAway && !settingsOpen && !qaOpen;

  const closeSettings = useCallback(() => setSettingsOpen(false), []);

  // Which kind of change the next transition is: a page turn slides, a move
  // between the title card, the pages and the end card dissolves. Derived
  // during render (React's "storing information from previous renders").
  // The book animates its own turns, so it stays mounted from page to page.
  const motionKey = view === "reading" ? (asBook ? "page-book" : phone ? "page-phone" : `page-${currentPage}`) : view;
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
      <div className="on-dark flex h-full min-h-0 items-center justify-center bg-indigo-night px-6 text-ink">
        <div className="max-w-sm text-center">
          <BookOpen className="mx-auto mb-4 size-10 text-ink-soft" aria-hidden />
          <p className="font-display text-[1.375rem] font-semibold">{say("This story has no pages yet")}</p>
          <p className="mt-2 text-[1.0625rem] text-ink-soft">{say("Try another story from the {0}.", empireName)}</p>
          <Link href={empireHref} className={cn(buttonVariants({ variant: "primary", size: "md" }), "mt-6")}>
            {say("Back to the {0}", empireName)}
          </Link>
        </div>
      </div>
    );
  }

  // The title and end cards run full-bleed under a see-through HUD; pages get
  // the solid glass bar so the text never sits under chrome.
  const stage = shownView !== "reading";
  const TitleTag = stage ? "p" : "h1";
  const progressValue = view === "title" ? 0 : view === "finished" ? totalPages : currentPage + 1;
  const progressPercent = totalPages > 0 ? (progressValue / totalPages) * 100 : 0;
  const statusLabel =
    view === "title"
      ? say("{0} parts", totalPages)
      : view === "finished"
        ? say("Finished")
        : say("Part {0} of {1}", currentPage + 1, totalPages);
  const fraction =
    view === "finished" ? 1 : view === "title" || !totalPages ? 0 : (currentPage + (asBook ? withinPage : 0.5)) / totalPages;
  const pad = (n: number) => String(n).padStart(2, "0");
  const iconButton = cn(buttonVariants({ variant: "ghost", size: "icon" }), CHROME.ghost, "[&_svg]:size-6");

  const viewProps: ReaderViewProps = {
    story,
    t,
    theme,
    prefs,
    empireName,
    empireHref,
    timePeriod: empire?.timePeriod,
    empireColor: empire?.color,
    empireArt: empire?.imageUrl,
  };

  // On a phone these two move from the top bar to the thumb's end of the screen.
  const dockTools = phone && view === "reading";
  const listenButton = (voiced || aloud.supported) && view === "reading" ? (
    <button
      type="button"
      onClick={voiced ? () => setListening(true) : aloud.toggle}
      aria-pressed={isAloud}
      aria-label={say("Read aloud")}
      title={isAloud ? say("Stop reading aloud") : say("Read this page aloud")}
      className={cn(iconButton, "sm:w-auto sm:gap-2 sm:px-3", isAloud && "bg-turmeric text-on-gold hover:bg-[#FFC85C]")}
    >
      {isAloud ? <Square aria-hidden className="fill-current" /> : <ListenGlyph />}
      <span className="hidden text-[0.95rem] font-semibold sm:inline" aria-hidden>
        {isAloud ? say("Stop") : say("Listen")}
      </span>
    </button>
  ) : null;
  const settingsButton = (
    <button
      ref={settingsButtonRef}
      type="button"
      onClick={() => setSettingsOpen((v) => !v)}
      className={cn(iconButton, settingsOpen && "bg-tint/10")}
      aria-label={say("Reading settings")}
      aria-haspopup="dialog"
      aria-expanded={settingsOpen}
    >
      <TextGlyph />
    </button>
  );
  const settingsPanel = (
    <AnimatePresence>
      {settingsOpen && (
        <ReaderSettings
          theme={theme}
          setTheme={setTheme}
          prefs={prefs}
          aids={{ guide, still, pageSound, voiceRate }}
          setPrefs={setPrefs}
          hasVoice={aloud.supported}
          layout={roomy ? layout : undefined}
          setLayout={setLayout}
          onClose={closeSettings}
          triggerRef={settingsButtonRef}
        />
      )}
    </AnimatePresence>
  );

  return (
    <MotionConfig reducedMotion={still ? "always" : "user"}>
      <div
        ref={containerRef}
        className={cn("on-dark relative flex h-full min-h-0 w-full flex-col overflow-hidden text-ink", t.ground)}
      >
        {listening && (
          <Storytime
            story={story}
            english={english ?? story}
            tracks={narration}
            start={view === "title" ? null : currentPage}
            empireName={say(empireName)}
            still={reduceMotion}
            onPart={heardPart}
            close={(page) => {
              setListening(false);
              openAt(page);
            }}
            finish={() => {
              setListening(false);
              recordFinish();
              setCurrentPage(totalPages - 1);
              setDirection(1);
              setView("finished");
            }}
          />
        )}
        {view === "reading" ? (
          <ReadingRoom story={story} page={currentPage} fraction={fraction} fallbackArt={empire?.imageUrl} color={empire?.color} still={reduceMotion} />
        ) : null}
        <header
          className={cn(
            "z-30 shrink-0",
            phone && view === "finished"
              ? "over-art absolute inset-x-0 top-0 bg-[linear-gradient(180deg,rgb(3_4_12/0.75),transparent)] text-ink"
              : stage
              ? "on-dark absolute inset-x-0 top-0 bg-[linear-gradient(180deg,rgb(var(--shade)/0.8),rgb(var(--shade)/0.35)_70%,transparent)] text-ink light:border-b light:border-line light:bg-indigo-night light:bg-none"
              : asBook
                ? "on-dark relative"
                : cn(
                    "relative border-b transition-transform duration-300 ease-page phone:absolute phone:inset-x-0 phone:top-0",
                    // What is left showing is the trail of how far along the reader is.
                    away && "phone:-translate-y-[calc(100%-1.0625rem)] phone:focus-within:translate-y-0",
                    phone && overScene ? "over-art border-transparent text-ink" : CHROME.bar,
                    phone && "transition-[translate,transform,background-color]",
                  ),
          )}
        >
          <div className="flex h-14 items-center gap-1 px-1.5 sm:gap-2 sm:px-3 [@media(orientation:landscape)_and_(max-height:520px)]:h-12 [@media(orientation:landscape)_and_(max-height:520px)]:pl-[max(0.75rem,env(safe-area-inset-left))] [@media(orientation:landscape)_and_(max-height:520px)]:pr-[max(0.75rem,env(safe-area-inset-right))]">
            <Link
              href={empireHref}
              className={cn(iconButton, "lg:w-auto lg:gap-2 lg:px-3")}
              aria-label={say("Back to the {0}", empireName)}
            >
              <ArrowLeft aria-hidden />
              <span className="hidden text-[0.95rem] font-semibold lg:inline">{say(empireName)}</span>
            </Link>
            <span className="hidden h-6 w-px shrink-0 bg-tint/15 lg:block" aria-hidden />
            <div className="min-w-0 flex-1 px-1 lg:px-2">
              {/* The cards carry the title as the page's heading themselves; the HUD keeps only the counter. */}
              <TitleTag
                className={cn(
                  "truncate font-display text-[1.0625rem] font-semibold leading-tight tracking-[-0.01em] sm:text-[1.15rem]",
                  stage && "sr-only",
                )}
              >
                {story.title}
              </TitleTag>
              {/* The open book prints its own page number. */}
              <p className={cn("hud-label mt-0.5 truncate tabular-nums text-ink-soft", asBook && view === "reading" && "hidden")} aria-hidden>
                {view === "reading" ? (
                  <>
                    <span className="text-gold-ink">{pad(currentPage + 1)}</span> / {pad(totalPages)}
                  </>
                ) : view === "finished" ? (
                  say("The end")
                ) : null}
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
              aria-label={say("This story is AI-generated fiction. Read the disclaimer.")}
            >
              {say("AI fiction")}
            </Link>
            {dockTools ? null : listenButton}
            <span className="hidden sm:contents">
              <LanguageButton className="max-sm:hidden" />
              <ThemeButton />
            </span>
            {dockTools ? null : settingsButton}
            <button
              type="button"
              onClick={() => toggleBookmark(storyId, currentPage)}
              disabled={view !== "reading"}
              className={iconButton}
              aria-label={isBookmarked ? say("Remove bookmark from part {0}", currentPage + 1) : say("Bookmark part {0}", currentPage + 1)}
              aria-pressed={isBookmarked}
            >
              <RibbonGlyph filled={isBookmarked} className={cn(isBookmarked && "text-gold-ink")} />
            </button>
            <button
              type="button"
              onClick={toggleFullscreen}
              className={cn(iconButton, "hidden sm:inline-flex")}
              aria-label={isFullscreen ? say("Exit full screen") : say("Full screen")}
              aria-pressed={isFullscreen}
            >
              {isFullscreen ? <Minimize aria-hidden /> : <Maximize aria-hidden />}
            </button>
          </div>

          <div
            className={cn("absolute inset-x-0 -bottom-px h-[2px] bg-tint/10", (stage || asBook || phone) && "opacity-0")}
            role="progressbar"
            aria-label={say("Reading progress")}
            aria-valuemin={0}
            aria-valuemax={totalPages}
            aria-valuenow={progressValue}
            aria-valuetext={view === "title" ? say("Not started") : view === "finished" ? say("Finished") : statusLabel}
          >
            <div
              className="h-full rounded-r-full bg-turmeric shadow-[0_0_12px_rgba(255,182,39,0.55)] transition-[width] duration-500 ease-page"
              style={{ width: `${progressPercent}%` }}
            />
          </div>

          {phone && !stage ? <PhoneTrail page={currentPage} total={totalPages} /> : null}
          {phone ? null : settingsPanel}
        </header>
        {phone ? settingsPanel : null}

        {looking ? <LookInside {...looking} title={story.title} still={reduceMotion} onClose={() => setLooking(null)} /> : null}

        <div className="flex min-h-0 flex-1">
          <div
            className={cn(
              "@container relative min-h-0 min-w-0 flex-1",
              !stage && asBook && "px-14 pb-1 pt-1 3xl:px-24",
              !stage && !asBook && "sm:p-4 lg:px-20 lg:py-6 xl:p-6 [@media(orientation:landscape)_and_(max-height:520px)]:p-0",
            )}
          >
            {guide && !stage ? <ReadingGuide onDark={t.onDark} arrows={asBook} /> : null}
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
                // The open book and the phone's leaves have their own way of being pulled.
                drag={coarsePointer && !(phone && view !== "title") && (!asBook || reduceMotion || view !== "reading") ? "x" : false}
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
                    onListen={voiced ? () => setListening(true) : undefined}
                    listenMinutes={recording && Math.round(recording.duration / 60)}
                    onStart={() => openAt(0)}
                    onResume={(page) => openAt(page - 1)}
                  />
                ) : view === "finished" && phone ? (
                  <PhoneFinish
                    {...viewProps}
                    still={reduceMotion}
                    fresh={fresh}
                    onBack={handPrev}
                    onReadAgain={() => {
                      setDirection(-1);
                      setCurrentPage(0);
                      setView("title");
                    }}
                  />
                ) : view === "finished" ? (
                  <FinishView
                    {...viewProps}
                    onReadAgain={() => {
                      setDirection(-1);
                      setCurrentPage(0);
                      setView("title");
                    }}
                    onBack={handPrev}
                  />
                ) : asBook ? (
                  <div className="flex h-full flex-col">
                    <article className="min-h-0 flex-1" aria-label={say("Part {0} of {1}", currentPage + 1, totalPages)}>
                      <BookSpread
                        ref={bookRef}
                        story={story}
                        color={empire?.color}
                        pages={pages}
                        page={currentPage}
                        t={t}
                        prefs={prefs}
                        reduceMotion={reduceMotion}
                        openAtEnd={fromEnd}
                        openFrom={openFrom}
                        onOpened={() => setOpenFrom(null)}
                        onSpread={setWithinPage}
                        pageSound={pageSound}
                        onPull={pulled}
                        onLook={setLooking}
                      />
                    </article>
                    <nav
                      aria-label={say("Page navigation")}
                      className={cn(
                        "grid h-[4.75rem] shrink-0 grid-cols-[1fr_auto_1fr] items-center gap-6",
                      )}
                    >
                      <button
                        type="button"
                        onClick={handPrev}
                        className={cn(buttonVariants({ variant: "outline-dark", size: "md" }), "justify-self-start bg-indigo-night/60 backdrop-blur-sm")}
                      >
                        <ArrowLeft aria-hidden />
                        {say("Back")}
                      </button>
                      <HourArc
                        page={currentPage}
                        total={totalPages}
                        fraction={fraction}
                        onPage={(p) => {
                          setDirection(p > currentPage ? 1 : -1);
                          setCurrentPage(p);
                        }}
                      />
                      <div className="flex items-center gap-3 justify-self-end">
                        <button
                          ref={qaLauncherRef}
                          type="button"
                          onClick={() => {
                            setQaUsed(true);
                            setQaOpen((v) => !v);
                          }}
                          aria-expanded={qaOpen}
                          aria-haspopup="dialog"
                          className={cn("inline-flex h-11 items-center gap-2 rounded-full pl-1 pr-4 text-[0.95rem] font-semibold", CHROME.launcher)}
                        >
                          <span className={cn("grid size-9 place-items-center rounded-full", CHROME.owlDisc)} aria-hidden>
                            <StoryOwl size={26} crown={false} pose="think" animate={false} />
                          </span>
                          {qaOpen ? say("Close") : say("Ask")}
                        </button>
                        <button type="button" onClick={handNext} className={cn(buttonVariants({ variant: "primary", size: "md" }), "min-w-28")}>
                          {fraction >= 1 ? say("Finish") : say("Turn")}
                          <ArrowRight aria-hidden />
                        </button>
                      </div>
                    </nav>
                  </div>
                ) : phone ? (
                  <PhoneBook
                    story={story}
                    pages={pages}
                    page={currentPage}
                    t={t}
                    theme={theme}
                    prefs={prefs}
                    color={empire?.color}
                    still={reduceMotion}
                    barsAway={away}
                    onPull={pulled}
                    onPrev={handPrev}
                    onNext={handNext}
                    onLook={setLooking}
                    onScene={setOverScene}
                    listen={listenButton}
                    settings={settingsButton}
                    onAsk={openQa}
                    qaOpen={qaOpen}
                    qaLauncherRef={qaLauncherRef}
                  />
                ) : (
                  <PageView
                    {...viewProps}
                    page={currentPageData}
                    pageNumber={currentPage + 1}
                    totalPages={totalPages}
                    onPrev={handPrev}
                    onNext={handNext}
                    onLook={setLooking}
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
                <EdgeZone wide={asBook} side="left" onClick={handPrev} />
                <EdgeZone wide={asBook} side="right" onClick={handNext} />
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
          {desktop && !(asBook && view === "reading") && (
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
              aria-label={qaOpen ? say("Close questions") : say("Ask about this story")}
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
              <span className="[:lang(ta)_&]:text-[0.625rem]">{qaOpen ? say("Close") : say("Ask")}</span>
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
              {owlStrings(say).askAboutSelection}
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
function EdgeZone({ side, wide, onClick }: { side: "left" | "right"; wide: boolean; onClick: () => void }) {
  const Icon = side === "left" ? ChevronLeft : ChevronRight;
  return (
    <button
      type="button"
      tabIndex={-1}
      aria-hidden
      onClick={onClick}
      className={cn(
        "group absolute inset-y-0 z-10 hidden w-16 cursor-pointer items-center justify-center lg:flex",
        wide ? "w-12 3xl:w-20" : "xl:w-6 xl:[&_svg]:size-5",
        side === "left" ? "left-0" : "right-0",
      )}
    >
      <Icon className="size-8 text-ink-soft opacity-0 transition-opacity duration-150 group-hover:opacity-70" />
    </button>
  );
}
