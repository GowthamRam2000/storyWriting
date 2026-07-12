"use client";

import { useState, useCallback, useEffect, useRef, useMemo } from "react";
import { motion, AnimatePresence, type PanInfo } from "framer-motion";
import {
  ChevronLeft,
  ChevronRight,
  Maximize,
  Minimize,
  Bookmark,
  X,
  BookOpen,
  Palette,
  Type,
} from "lucide-react";
import { marked } from "marked";
import Link from "next/link";
import { Story, Page } from "@/types";
import { useReaderStore, type Theme, type FontSize, type LineHeight } from "@/stores/readerStore";
import { useUiStore } from "@/stores/uiStore";
import { ReaderQaHelp } from "@/components/reader/ReaderQaHelp";
import { fireConfetti } from "@/components/reader/Confetti";
import { StoryOwl } from "@/components/icons/StoryOwl";

interface BookReaderProps {
  story: Story;
  onClose?: () => void;
}

const fontSizeMap: Record<FontSize, string> = {
  sm: "text-[15px]",
  md: "text-[17px]",
  lg: "text-[20px]",
};

const lineHeightMap: Record<LineHeight, string> = {
  comfortable: "leading-[2.0]",
  normal: "leading-[1.85]",
  compact: "leading-[1.65]",
};

const themeMap: Record<
  Theme,
  { bg: string; text: string; page: string; border: string; accent: string; label: string; fontClass: string }
> = {
  parchment: {
    bg: "bg-[#F5EBD0]",
    text: "text-[#2C2416]",
    page: "bg-[#FFF8F0]",
    border: "border-[#D4C5B0]",
    accent: "#FF9933",
    label: "Parchment",
    fontClass: "font-serif",
  },
  white: {
    bg: "bg-gray-100",
    text: "text-gray-900",
    page: "bg-white",
    border: "border-gray-200",
    accent: "#000080",
    label: "Day",
    fontClass: "font-sans",
  },
  dark: {
    bg: "bg-[#121212]",
    text: "text-[#E0D8C8]",
    page: "bg-[#1E1E1E]",
    border: "border-gray-700",
    accent: "#FF9933",
    label: "Night",
    fontClass: "font-serif",
  },
  kids: {
    bg: "bg-gradient-to-br from-[#FFF3E0] via-[#FFE0F0] to-[#E0F7FA]",
    text: "text-[#2C2416]",
    page: "bg-white/95",
    border: "border-candy/30",
    accent: "#FF5C8A",
    label: "Kids",
    fontClass: "font-baloo",
  },
};

function SinglePageView({
  page,
  fontSize,
  lineHeight,
  theme,
  pageNumber,
  totalPages,
}: {
  page: Page;
  fontSize: FontSize;
  lineHeight: LineHeight;
  theme: Theme;
  pageNumber: number;
  totalPages: number;
}) {
  const t = themeMap[theme];
  const htmlContent = useMemo(() => {
    return marked.parse(page.content || "", { breaks: true, gfm: true }) as string;
  }, [page.content]);

  return (
    <div
      className={`relative h-full min-h-0 flex flex-col ${t.page} ${t.text} rounded-xl overflow-hidden shadow-pop`}
      role="region"
      aria-label={`Page ${pageNumber} of ${totalPages}`}
    >
      <div className="flex items-center justify-between px-5 pt-4 pb-1 select-none">
        <span className="text-[11px] font-medium opacity-40 tracking-widest uppercase">
          {pageNumber === 1 ? "Title Page" : `Page ${pageNumber}`}
        </span>
        <span className="text-[11px] opacity-40">
          {pageNumber} / {totalPages}
        </span>
      </div>

      <div className="flex-1 min-h-0 overflow-y-auto px-5 py-3 scrollbar-thin">
        {page.imageUrl && (
          <motion.div
            className="mb-6"
            initial={{ opacity: 0, scale: 0.96 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
          >
            <div className="relative rounded-xl overflow-hidden shadow-md bg-black/5">
              <img
                src={page.imageUrl}
                alt={page.imageDescription || `Illustration for page ${page.number}`}
                className="w-full h-auto object-contain max-h-[55vh] min-h-[280px] rounded-xl"
                loading="lazy"
              />
            </div>
            {page.imageDescription && (
              <p className="mt-2 text-[11px] text-center opacity-50 italic">
                {page.imageDescription}
              </p>
            )}
          </motion.div>
        )}

        <div
          className={`${t.fontClass} ${fontSizeMap[fontSize]} ${lineHeightMap[lineHeight]} prose-headings:font-bold prose-headings:mb-2 prose-headings:mt-4 prose-p:mb-3 prose-p:mt-0 prose-em:italic prose-strong:font-bold`}
          dangerouslySetInnerHTML={{ __html: htmlContent }}
        />
      </div>

      <div className="px-5 pb-4 pt-1">
        <div className="flex items-center justify-center gap-2">
          <div className={`h-px flex-1 ${theme === "dark" ? "bg-gray-700" : "bg-stone-200"}`} />
          <span className="text-[11px] opacity-30 font-serif">{pageNumber}</span>
          <div className={`h-px flex-1 ${theme === "dark" ? "bg-gray-700" : "bg-stone-200"}`} />
        </div>
      </div>
    </div>
  );
}

function ProgressRing({ percent, color, size = 36 }: { percent: number; color: string; size?: number }) {
  const stroke = 3;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (percent / 100) * circumference;
  return (
    <svg width={size} height={size} className="shrink-0" aria-hidden>
      <circle
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        stroke="currentColor"
        strokeOpacity={0.15}
        strokeWidth={stroke}
      />
      <motion.circle
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        stroke={color}
        strokeWidth={stroke}
        strokeLinecap="round"
        strokeDasharray={circumference}
        initial={{ strokeDashoffset: circumference }}
        animate={{ strokeDashoffset: offset }}
        transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
        transform={`rotate(-90 ${size / 2} ${size / 2})`}
      />
      <text
        x="50%"
        y="50%"
        textAnchor="middle"
        dy="0.35em"
        fontSize="9"
        fontWeight="700"
        fill={color}
      >
        {Math.round(percent)}%
      </text>
    </svg>
  );
}

function KidsModeToggle({
  isDark,
  setTheme,
}: {
  isDark: boolean;
  setTheme: (t: Theme) => void;
}) {
  const kidsMode = useUiStore((s) => s.kidsMode);
  const setKidsMode = useUiStore((s) => s.setKidsMode);

  const handleToggle = () => {
    const next = !kidsMode;
    setKidsMode(next);
    if (next) setTheme("kids");
  };

  return (
    <button
      type="button"
      onClick={handleToggle}
      className={`flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11px] font-semibold transition focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron/50 ${
        kidsMode
          ? "bg-candy-soft text-candy-ink shadow-sticker-candy"
          : isDark
            ? "text-gray-300 hover:bg-gray-800"
            : "text-ink-soft hover:bg-gray-100"
      }`}
      aria-label="Kids mode — larger text and warmer colors"
      aria-pressed={kidsMode}
      title="Kids mode"
    >
      Kids mode
    </button>
  );
}

function ThemeMenu({
  theme,
  setTheme,
  accent,
}: {
  theme: Theme;
  setTheme: (t: Theme) => void;
  accent: string;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((v) => !v)}
        className={`p-2 rounded-lg transition focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron/50 ${theme === "dark" ? "hover:bg-gray-800" : "hover:bg-gray-100"}`}
        title="Choose theme"
        aria-label="Choose reading theme"
        aria-expanded={open}
      >
        <Palette size={15} style={{ color: accent }} />
      </button>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: -6, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -6, scale: 0.95 }}
            transition={{ duration: 0.18, ease: [0.22, 1, 0.36, 1] }}
            className={`absolute right-0 top-full mt-2 w-40 rounded-xl border shadow-pop p-1 z-40 ${
              theme === "dark" ? "bg-[#1A1A1A] border-gray-700" : "bg-white border-stone-200"
            }`}
            role="menu"
          >
            {(Object.keys(themeMap) as Theme[]).map((t) => (
              <button
                key={t}
                onClick={() => {
                  setTheme(t);
                  setOpen(false);
                }}
                className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition ${
                  theme === t
                    ? theme === "dark"
                      ? "bg-gray-800 text-white"
                      : "bg-saffron/10 text-saffron font-semibold"
                    : theme === "dark"
                    ? "text-gray-300 hover:bg-gray-800"
                    : "text-gray-700 hover:bg-gray-100"
                }`}
                role="menuitemradio"
                aria-checked={theme === t}
              >
                <span
                  className="w-3 h-3 rounded-full"
                  style={{ backgroundColor: themeMap[t].accent }}
                />
                {themeMap[t].label}
              </button>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

function FontSizeMenu({
  fontSize,
  setFontSize,
  lineHeight,
  setLineHeight,
  accent,
  isDark,
}: {
  fontSize: FontSize;
  setFontSize: (s: FontSize) => void;
  lineHeight: LineHeight;
  setLineHeight: (l: LineHeight) => void;
  accent: string;
  isDark: boolean;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((v) => !v)}
        className={`p-2 rounded-lg transition focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron/50 ${isDark ? "hover:bg-gray-800" : "hover:bg-gray-100"}`}
        title="Text settings"
        aria-label="Text settings"
        aria-expanded={open}
      >
        <Type size={15} style={{ color: accent }} />
      </button>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: -6, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -6, scale: 0.95 }}
            transition={{ duration: 0.18, ease: [0.22, 1, 0.36, 1] }}
            className={`absolute right-0 top-full mt-2 w-52 rounded-xl border shadow-pop p-3 z-40 ${
              isDark ? "bg-[#1A1A1A] border-gray-700" : "bg-white border-stone-200"
            }`}
          >
            <p className={`text-[10px] font-semibold uppercase tracking-wider mb-2 ${isDark ? "text-gray-400" : "text-gray-500"}`}>
              Font size
            </p>
            <div className={`flex items-center rounded-lg p-0.5 mb-3 ${isDark ? "bg-gray-800" : "bg-gray-100"}`}>
              {(["sm", "md", "lg"] as FontSize[]).map((size) => (
                <button
                  key={size}
                  onClick={() => setFontSize(size)}
                  className={`flex-1 py-1 rounded-md text-xs font-medium transition ${
                    fontSize === size
                      ? isDark
                        ? "bg-gray-700 shadow-sm text-white"
                        : "bg-white shadow-sm text-gray-900"
                      : isDark
                      ? "text-gray-400 hover:text-gray-200"
                      : "text-gray-500 hover:text-gray-700"
                  }`}
                >
                  {size === "sm" ? "Small" : size === "md" ? "Medium" : "Large"}
                </button>
              ))}
            </div>
            <p className={`text-[10px] font-semibold uppercase tracking-wider mb-2 ${isDark ? "text-gray-400" : "text-gray-500"}`}>
              Line spacing
            </p>
            <div className={`flex items-center rounded-lg p-0.5 ${isDark ? "bg-gray-800" : "bg-gray-100"}`}>
              {(["compact", "normal", "comfortable"] as LineHeight[]).map((lh) => (
                <button
                  key={lh}
                  onClick={() => setLineHeight(lh)}
                  className={`flex-1 py-1 rounded-md text-[11px] font-medium transition ${
                    lineHeight === lh
                      ? isDark
                        ? "bg-gray-700 shadow-sm text-white"
                        : "bg-white shadow-sm text-gray-900"
                      : isDark
                      ? "text-gray-400 hover:text-gray-200"
                      : "text-gray-500 hover:text-gray-700"
                  }`}
                >
                  {lh === "compact" ? "Tight" : lh === "normal" ? "Normal" : "Cozy"}
                </button>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default function BookReader({ story, onClose }: BookReaderProps) {
  const [currentPage, setCurrentPage] = useState(0);
  const [direction, setDirection] = useState(0);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [showControls, setShowControls] = useState(true);
  const [showPageDots, setShowPageDots] = useState(false);
  const [isMobile, setIsMobile] = useState(false);
  const [showCelebration, setShowCelebration] = useState(false);
  const [dragX, setDragX] = useState(0);
  const controlsTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const dotsTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  const {
    fontSize,
    lineHeight,
    theme,
    setPage: savePage,
    setFontSize,
    setLineHeight,
    setTheme,
    toggleBookmark,
    bookmarks,
    markFinished,
  } = useReaderStore();

  const recordStoryFinished = useUiStore((s) => s.recordStoryFinished);
  const unlockAchievement = useUiStore((s) => s.unlockAchievement);

  const pages = story.pages || [];
  const totalPages = pages.length;
  const storyId = story.id || "";
  const isBookmarked = (bookmarks[storyId] || []).includes(currentPage);
  const isDark = theme === "dark";
  const t = themeMap[theme];

  useEffect(() => {
    const checkMobile = () => setIsMobile(window.innerWidth < 768);
    checkMobile();
    window.addEventListener("resize", checkMobile);
    return () => window.removeEventListener("resize", checkMobile);
  }, []);

  useEffect(() => {
    savePage(currentPage);
  }, [currentPage, savePage]);

  const goNext = useCallback(() => {
    if (currentPage >= totalPages - 1) {
      if (!showCelebration && totalPages > 0) {
        setShowCelebration(true);
        markFinished(storyId);
        recordStoryFinished(storyId);
        unlockAchievement("first-story-finished");
        fireConfetti();
      }
      return;
    }
    setDirection(1);
    setCurrentPage((p) => p + 1);
  }, [currentPage, totalPages, showCelebration, markFinished, storyId, recordStoryFinished, unlockAchievement]);

  const goPrev = useCallback(() => {
    if (currentPage > 0) {
      setDirection(-1);
      setCurrentPage((p) => p - 1);
    }
  }, [currentPage]);

  useEffect(() => {
    const handleKey = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target?.closest("[data-reader-qa='true']")) return;

      const isTyping =
        target instanceof HTMLInputElement ||
        target instanceof HTMLTextAreaElement ||
        target instanceof HTMLSelectElement ||
        target?.isContentEditable;
      if (isTyping) return;

      if (e.key === "ArrowRight" || e.key === " ") {
        e.preventDefault();
        goNext();
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        goPrev();
      } else if (e.key === "Escape" && isFullscreen) {
        setIsFullscreen(false);
      }
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [goNext, goPrev, isFullscreen]);

  const handleMouseMove = () => {
    setShowControls(true);
    if (controlsTimeoutRef.current) clearTimeout(controlsTimeoutRef.current);
    controlsTimeoutRef.current = setTimeout(() => setShowControls(false), 3000);
  };

  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      containerRef.current?.requestFullscreen();
      setIsFullscreen(true);
    } else {
      document.exitFullscreen();
      setIsFullscreen(false);
    }
  };

  const handleDragEnd = (_e: unknown, info: PanInfo) => {
    setDragX(0);
    const threshold = 80;
    if (info.offset.x < -threshold) goNext();
    else if (info.offset.x > threshold) goPrev();
  };

  const currentPageData = pages[currentPage];
  const progressPercent = totalPages > 0 ? ((currentPage + 1) / totalPages) * 100 : 0;

  if (!currentPageData) {
    return (
      <div className={`h-full min-h-0 flex items-center justify-center ${t.bg} ${t.text}`}>
        <div className="text-center">
          <BookOpen size={48} className="mx-auto mb-4 opacity-30" />
          <p className="font-serif text-lg opacity-50">No pages to display</p>
        </div>
      </div>
    );
  }

  return (
    <div
      ref={containerRef}
      className={`relative w-full h-full min-h-0 ${t.bg} flex flex-col overflow-hidden`}
      onMouseMove={handleMouseMove}
      onClick={handleMouseMove}
    >
      {/* Top toolbar */}
      <AnimatePresence>
        {showControls && (
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.2 }}
            className={`absolute top-0 left-0 right-0 z-30 flex items-center justify-between px-3 sm:px-4 py-2.5 ${
              isDark ? "bg-[#1A1A1A]/90" : "bg-white/85"
            } backdrop-blur-xl border-b ${t.border}`}
          >
            <div className="flex items-center gap-2 min-w-0">
              {onClose && (
                <button
                  onClick={onClose}
                  className="p-2 -ml-1 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition shrink-0 focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron/50"
                  aria-label="Close book"
                >
                  <X size={18} className={t.text} />
                </button>
              )}
              <div className="min-w-0 flex items-center gap-2">
                <div className="min-w-0 hidden sm:block">
                  <h2 className={`font-serif text-sm font-bold ${t.text} truncate`}>
                    {story.title}
                  </h2>
                  {story.subtitle && (
                    <p className={`text-xs opacity-60 truncate`}>{story.subtitle}</p>
                  )}
                </div>
                <Link
                  href="/disclaimer/"
                  className={`shrink-0 inline-flex items-center rounded-full border px-2 py-0.5 text-[10px] font-semibold transition hover:opacity-90 focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron/50 ${
                    isDark
                      ? "border-saffron/40 bg-saffron/15 text-sunshine"
                      : "border-sunshine/40 bg-sunshine-soft text-sunshine-ink"
                  }`}
                  aria-label="This story is AI-generated fiction. Learn more on our disclaimer page."
                >
                  AI fiction
                </Link>
              </div>
            </div>

            <div className="flex items-center gap-0.5 sm:gap-1">
              <ProgressRing percent={progressPercent} color={t.accent} size={36} />

              <FontSizeMenu
                fontSize={fontSize}
                setFontSize={setFontSize}
                lineHeight={lineHeight}
                setLineHeight={setLineHeight}
                accent={t.accent}
                isDark={isDark}
              />

              <KidsModeToggle isDark={isDark} setTheme={setTheme} />

              <ThemeMenu theme={theme} setTheme={setTheme} accent={t.accent} />

              <button
                onClick={() => toggleBookmark(storyId, currentPage)}
                className={`p-2 rounded-lg transition focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron/50 ${isDark ? "hover:bg-gray-800" : "hover:bg-gray-100"}`}
                title="Bookmark this page"
                aria-label={isBookmarked ? "Remove bookmark" : "Bookmark this page"}
                aria-pressed={isBookmarked}
              >
                <motion.div
                  key={isBookmarked ? "filled" : "outline"}
                  initial={{ scale: 0.4, rotate: -30, opacity: 0 }}
                  animate={{ scale: 1, rotate: 0, opacity: 1 }}
                  transition={{ type: "spring", stiffness: 500, damping: 12 }}
                  whileTap={{ scale: 0.85 }}
                >
                  <Bookmark size={15} className={isBookmarked ? "fill-saffron text-saffron" : t.text} />
                </motion.div>
              </button>

              <button
                onClick={toggleFullscreen}
                className={`p-2 rounded-lg transition hidden sm:flex focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron/50 ${isDark ? "hover:bg-gray-800" : "hover:bg-gray-100"}`}
                title="Fullscreen"
                aria-label="Toggle fullscreen"
              >
                {isFullscreen ? <Minimize size={15} className={t.text} /> : <Maximize size={15} className={t.text} />}
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Page content with swipe + depth turn */}
      <div className="flex-1 min-h-0 flex items-center justify-center p-3 sm:p-4 md:p-6 pt-14 pb-14" style={{ perspective: "1500px" }}>
        <div className={`relative w-full h-full min-h-0 max-h-full ${isMobile ? "max-w-lg" : "max-w-5xl"}`} style={{ transformStyle: "preserve-3d" }}>
          <motion.div
            key={currentPage}
            custom={direction}
            drag="x"
            dragConstraints={{ left: 0, right: 0 }}
            dragElastic={0.2}
            onDrag={(_, info) => setDragX(info.offset.x)}
            onDragEnd={handleDragEnd}
            initial={{ opacity: 0, x: direction > 0 ? 80 : direction < 0 ? -80 : 0, rotateY: direction > 0 ? 25 : direction < 0 ? -25 : 0 }}
            animate={{ opacity: 1, x: dragX, rotateY: 0 }}
            exit={{ opacity: 0, x: direction > 0 ? -80 : 80, rotateY: direction > 0 ? -25 : 25 }}
            transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
            className="h-full min-h-0 cursor-grab active:cursor-grabbing"
            style={{ transformStyle: "preserve-3d" }}
          >
            <SinglePageView
              page={currentPageData}
              fontSize={fontSize}
              lineHeight={lineHeight}
              theme={theme}
              pageNumber={currentPage + 1}
              totalPages={totalPages}
            />
          </motion.div>
        </div>
      </div>

      {/* Owl celebrate peek at 90% progress */}
      <AnimatePresence>
        {progressPercent >= 90 && !showCelebration && (
          <motion.div
            initial={{ x: 80, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: 80, opacity: 0 }}
            transition={{ type: "spring", stiffness: 200, damping: 18 }}
            className="absolute bottom-20 right-3 sm:right-6 z-20 pointer-events-none"
          >
            <div className="flex flex-col items-center gap-1">
              <motion.div
                animate={{ y: [0, -6, 0], rotate: [0, -5, 5, 0] }}
                transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
              >
                <StoryOwl size={56} pose="celebrate" />
              </motion.div>
              <span className="rounded-full bg-sunshine px-2 py-0.5 text-[10px] font-bold text-sunshine-ink shadow-sticker-sunshine">
                Almost there!
              </span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Bottom navigation */}
      <AnimatePresence>
        {showControls && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            transition={{ duration: 0.2 }}
            className={`absolute bottom-0 left-0 right-0 z-30 flex items-center justify-between px-3 sm:px-4 py-2.5 ${
              isDark ? "bg-[#1A1A1A]/90" : "bg-white/85"
            } backdrop-blur-xl border-t ${t.border}`}
          >
            <motion.button
              whileTap={{ scale: 0.94 }}
              onClick={goPrev}
              disabled={currentPage === 0}
              className={`flex items-center gap-1 px-2 sm:px-3 py-2 rounded-lg text-sm font-medium transition ${
                currentPage === 0
                  ? "opacity-30 cursor-not-allowed"
                  : isDark
                  ? "hover:bg-gray-800"
                  : "hover:bg-gray-100"
              } ${t.text}`}
              aria-label="Previous page"
            >
              <ChevronLeft size={16} />
              <span className="hidden sm:inline">Previous</span>
            </motion.button>

            <div
              className="flex-1 mx-3 sm:mx-4 max-w-xs sm:max-w-md cursor-pointer"
              onClick={() => {
                setShowPageDots((v) => !v);
                if (dotsTimeoutRef.current) clearTimeout(dotsTimeoutRef.current);
                dotsTimeoutRef.current = setTimeout(() => setShowPageDots(false), 4000);
              }}
            >
              <div className={`h-2 rounded-full ${isDark ? "bg-gray-800" : "bg-gray-200"}`}>
                <motion.div
                  className="h-2 rounded-full"
                  style={{ background: `linear-gradient(90deg, ${t.accent}, ${t.accent}CC)` }}
                  animate={{ width: `${progressPercent}%` }}
                  transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
                />
              </div>
              <div className="flex items-center justify-center gap-2 mt-1">
                <p className={`text-[11px] opacity-60 ${t.text}`}>
                  Page {currentPage + 1} of {totalPages}
                </p>
                {totalPages - currentPage - 1 > 0 && (
                  <motion.span
                    key={totalPages - currentPage - 1}
                    initial={{ scale: 0.6, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    transition={{ type: "spring", stiffness: 400, damping: 15 }}
                    className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                      isDark ? "bg-gray-800 text-saffron" : "bg-sunshine-soft text-sunshine-ink"
                    }`}
                  >
                    {totalPages - currentPage - 1} {totalPages - currentPage - 1 === 1 ? "page" : "pages"} left
                  </motion.span>
                )}
              </div>

              <AnimatePresence>
                {showPageDots && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: "auto" }}
                    exit={{ opacity: 0, height: 0 }}
                    className={`mt-2 flex flex-wrap gap-1.5 justify-center rounded-lg p-2 ${
                      isDark ? "bg-gray-800/80" : "bg-stone-50"
                    }`}
                  >
                    {pages.map((_, i) => (
                      <button
                        key={i}
                        onClick={(e) => {
                          e.stopPropagation();
                          setDirection(i > currentPage ? 1 : -1);
                          setCurrentPage(i);
                          setShowPageDots(false);
                        }}
                        className={`w-2 h-2 rounded-full transition-all ${
                          i === currentPage
                            ? "bg-saffron scale-125"
                            : i < currentPage
                            ? "bg-saffron/40"
                            : isDark
                            ? "bg-gray-600 hover:bg-gray-500"
                            : "bg-stone-300 hover:bg-stone-400"
                        }`}
                        aria-label={`Go to page ${i + 1}`}
                      />
                    ))}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>

            <motion.button
              whileTap={{ scale: 0.94 }}
              onClick={goNext}
              className={`flex items-center gap-1 px-2 sm:px-3 py-2 rounded-lg text-sm font-medium transition ${
                isDark ? "hover:bg-gray-800" : "hover:bg-gray-100"
              } ${t.text}`}
              aria-label="Next page"
            >
              <span className="hidden sm:inline">
                {currentPage >= totalPages - 1 ? "Finish" : "Next"}
              </span>
              <ChevronRight size={16} />
            </motion.button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Celebration overlay */}
      <AnimatePresence>
        {showCelebration && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-[100] flex items-center justify-center bg-black/40 backdrop-blur-sm p-4"
            onClick={() => setShowCelebration(false)}
          >
            <motion.div
              initial={{ scale: 0.7, y: 30, opacity: 0 }}
              animate={{ scale: 1, y: 0, opacity: 1 }}
              exit={{ scale: 0.8, opacity: 0 }}
              transition={{ type: "spring", stiffness: 220, damping: 18 }}
              className="rounded-3xl bg-white p-8 sm:p-10 text-center shadow-sticker-lg max-w-md"
              onClick={(e) => e.stopPropagation()}
            >
              <motion.div
                animate={{ y: [0, -8, 0], rotate: [0, -5, 5, 0] }}
                transition={{ duration: 1.2, repeat: Infinity, ease: "easeInOut" }}
                className="mx-auto mb-4 inline-block"
              >
                <StoryOwl size={80} pose="celebrate" followCursor />
              </motion.div>
              <h2 className="font-baloo text-2xl sm:text-3xl font-extrabold text-indiaNavy mb-2">
                You finished the story!
              </h2>
              <p className="text-ink-soft mb-6">
                Hooray! You read <strong className="text-ink">{story.title}</strong> from cover to cover.
              </p>
              <div className="flex flex-col sm:flex-row gap-3 justify-center">
                <button
                  onClick={() => setShowCelebration(false)}
                  className="rounded-2xl border-2 border-candy px-5 py-2.5 text-candy-ink font-bold shadow-sticker-candy hover:bg-candy hover:text-white transition"
                >
                  Read again
                </button>
                {onClose && (
                  <button
                    onClick={onClose}
                    className="rounded-2xl bg-gradient-to-r from-saffron to-[#E68A2E] px-5 py-2.5 text-white font-bold shadow-sticker hover:shadow-sticker-lg transition"
                  >
                    Pick another adventure
                  </button>
                )}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <ReaderQaHelp story={story} currentPageNumber={currentPage + 1} theme={theme} />

      {/* Touch zones */}
      <button
        className="absolute left-0 top-16 bottom-16 w-12 sm:w-16 z-20 cursor-pointer bg-transparent focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron/40"
        onClick={goPrev}
        aria-label="Previous page touch zone"
        tabIndex={-1}
      />
      <button
        className="absolute right-0 top-16 bottom-16 w-12 sm:w-16 z-20 cursor-pointer bg-transparent focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron/40"
        onClick={goNext}
        aria-label="Next page touch zone"
        tabIndex={-1}
      />
    </div>
  );
}