"use client";

import { useParams } from "next/navigation";
import { useEffect, useMemo, useState, useSyncExternalStore } from "react";
import Link from "next/link";
import { motion, AnimatePresence, useScroll, useTransform } from "framer-motion";
import {
  ArrowLeft,
  BookOpen,
  Clock,
  ChevronRight,
  AlertCircle,
  RefreshCw,
  LogIn,
  Search,
  X,
  CheckCircle2,
} from "lucide-react";
import { empires } from "@/lib/empires";
import { empireIconMap } from "@/components/icons/EmpireIcons";
import { Story } from "@/types";
import { LoadingDuel } from "@/components/ui/LoadingDuel";
import { useAuthStore } from "@/stores/authStore";
import { useReaderStore } from "@/stores/readerStore";
import { useNavigationProgress } from "@/components/ui/NavigationProgress";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { SpeechBubble } from "@/components/ui/SpeechBubble";
import { apiUrl } from "@/lib/backend-url";

interface StoriesResponse {
  items?: Story[];
  stories?: Story[];
}

const CRAYON_PALETTE = ["#FF9933", "#FF5C8A", "#4FC3F7", "#4FD1A8", "#FFD54F", "#9C6FE0", "#138808", "#FF6B35"];

type StoryFilter = "all" | "unread" | "reading" | "finished";
type StoryStatus = "unread" | "reading" | "finished";

const FILTER_LABELS: { id: StoryFilter; label: string }[] = [
  { id: "all", label: "All" },
  { id: "unread", label: "Unread" },
  { id: "reading", label: "In progress" },
  { id: "finished", label: "Finished" },
];

function pageTotal(story: Story): number {
  return story.pageCount || story.pages?.length || 0;
}

function StoryProgressBar({ page, total, color }: { page: number; total: number; color: string }) {
  const percent = total > 0 ? Math.min(100, Math.round((page / total) * 100)) : 0;
  return (
    <div className="mt-1.5">
      <div className="flex items-center justify-between text-[11px] font-semibold text-ink-soft">
        <span>
          Page {Math.max(1, page)} of {total}
        </span>
        <span>{percent}%</span>
      </div>
      <div
        className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-stone-200"
        role="progressbar"
        aria-valuenow={percent}
        aria-valuemin={0}
        aria-valuemax={100}
      >
        <div
          className="h-full rounded-full transition-[width] duration-500"
          style={{ width: `${percent}%`, backgroundColor: color }}
        />
      </div>
    </div>
  );
}

export default function EmpireDetailPage() {
  const params = useParams<{ empireId: string }>();
  const empireId = params?.empireId;
  const empire = empires.find((e) => e.id === empireId);
  const { user, initialized } = useAuthStore();

  const [stories, setStories] = useState<Story[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState<StoryFilter>("all");
  const start = useNavigationProgress((s) => s.start);
  const done = useNavigationProgress((s) => s.done);
  const progress = useReaderStore((s) => s.progress);
  const finishedStories = useReaderStore((s) => s.finishedStories);
  // Progress is read from localStorage, so it is empty on the server. Render
  // the progress-dependent UI only once the persisted store has rehydrated,
  // otherwise the first client paint would not match the server markup.
  const hydrated = useSyncExternalStore(
    (onChange) => useReaderStore.persist.onFinishHydration(onChange),
    () => useReaderStore.persist.hasHydrated(),
    () => false,
  );

  const statusOf = useMemo(() => {
    return (story: Story): StoryStatus => {
      if (!hydrated) return "unread";
      if (finishedStories.includes(story.id)) return "finished";
      const p = progress[story.id];
      if (!p) return "unread";
      if (p.total > 0 && p.page >= p.total) return "finished";
      return "reading";
    };
  }, [hydrated, finishedStories, progress]);

  const visibleStories = useMemo(() => {
    const q = query.trim().toLowerCase();
    return stories.filter((s) => {
      if (filter !== "all" && statusOf(s) !== filter) return false;
      if (!q) return true;
      return [s.title, s.subtitle, s.summary]
        .filter(Boolean)
        .some((field) => String(field).toLowerCase().includes(q));
    });
  }, [stories, query, filter, statusOf]);

  const continueStory = useMemo(() => {
    if (!hydrated) return null;
    return stories.find((s) => statusOf(s) === "reading") || null;
  }, [hydrated, stories, statusOf]);

  const { scrollY } = useScroll();
  const heroY = useTransform(scrollY, [0, 300], [0, 80]);
  const heroScale = useTransform(scrollY, [0, 300], [1.1, 1.2]);
  const heroOpacity = useTransform(scrollY, [0, 200], [1, 0.4]);

  // The listing endpoint is public — only opening a story requires an account,
  // so the catalog loads for signed-out visitors too.
  useEffect(() => {
    if (!empireId) return;

    let cancelled = false;
    const key = `empire-stories-${empireId}`;
    start(key);

    const fetchStories = async () => {
      try {
        setLoading(true);
        setError("");
        const res = await fetch(apiUrl(`/empires/${empireId}/stories`));
        if (cancelled) return;
        if (!res.ok) throw new Error("Failed to fetch stories");
        const data = (await res.json()) as StoriesResponse;
        if (cancelled) return;
        setStories(data.items || data.stories || []);
      } catch (err) {
        if (cancelled) return;
        setError("Could not load stories. Try again later.");
        console.error(err);
      } finally {
        if (cancelled) return;
        setLoading(false);
        done(key);
      }
    };
    fetchStories();
    return () => {
      cancelled = true;
      done(key);
    };
  }, [empireId, start, done]);

  if (!empire) {
    return (
      <main className="flex-1 flex items-center justify-center bg-cream px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center"
        >
          <AlertCircle className="mx-auto text-gray-300 mb-4" size={48} />
          <h1 className="font-baloo text-2xl font-bold text-ink mb-2">Empire not found</h1>
          <Link href="/empires/" className="text-saffron font-bold hover:underline">
            Back to all empires
          </Link>
        </motion.div>
      </main>
    );
  }

  const IconComponent = empire.icon ? empireIconMap[empire.icon] : null;

  return (
    <main className="flex-1 bg-cream">
      {/* Header / Hero with parallax */}
      <div className="relative overflow-hidden h-72 sm:h-80 md:h-96">
        <motion.div style={{ y: heroY, scale: heroScale, opacity: heroOpacity }} className="absolute inset-0">
          {empire.imageUrl ? (
            <motion.img
              src={empire.imageUrl}
              alt={empire.name}
              className="w-full h-full object-cover"
              initial={{ scale: 1.08 }}
              animate={{ scale: 1 }}
              transition={{ duration: 1.4, ease: [0.22, 1, 0.36, 1] }}
              onError={(e) => {
                (e.target as HTMLImageElement).style.display = "none";
              }}
            />
          ) : null}
          <div
            className="absolute inset-0"
            style={{
              background: `linear-gradient(135deg, ${empire.color}22 0%, ${empire.color}33 50%, ${empire.color}22 100%)`,
            }}
          />
          {/* Bottom-up scrim instead of a flat veil: keeps the heading legible
              without blurring away the only artwork on the page. */}
          <div className="absolute inset-0 bg-gradient-to-t from-cream via-cream/70 to-transparent" />
          <div
            className="absolute inset-0 opacity-[0.08]"
            style={{
              backgroundImage: `radial-gradient(circle at 2px 2px, ${empire.color} 1px, transparent 0)`,
              backgroundSize: "32px 32px",
            }}
          />
        </motion.div>

        <div className="relative px-4 sm:px-6 pt-20 pb-6 md:pt-24 md:pb-10 page-shell h-full flex flex-col justify-end">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <Link
              href="/empires/"
              className="inline-flex items-center gap-1.5 text-sm text-ink-soft bg-white/90 backdrop-blur-sm px-3 py-2 rounded-full mb-4 shadow-sticker hover:bg-white transition"
            >
              <ArrowLeft size={16} />
              Back to empires
            </Link>

            <div className="flex items-center gap-4 mb-4">
              <motion.div
                className="flex items-center justify-center w-16 h-16 sm:w-20 sm:h-20 rounded-3xl text-white shadow-sticker animate-wiggle"
                style={{ backgroundColor: empire.color }}
                whileHover={{ scale: 1.15, y: -4 }}
                transition={{ type: "spring", stiffness: 300, damping: 15 }}
              >
                {IconComponent ? (
                  <IconComponent size={32} />
                ) : (
                  <BookOpen size={32} />
                )}
              </motion.div>
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <div className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: empire.color }} />
                  <span className="text-xs sm:text-sm font-bold text-ink-soft tracking-wide uppercase">
                    {empire.region}
                  </span>
                </div>
                <h1 className="font-baloo text-3xl sm:text-4xl md:text-5xl font-extrabold text-indiaNavy">
                  {empire.name}
                </h1>
              </div>
            </div>

            <p className="text-ink-soft text-base sm:text-lg max-w-2xl leading-relaxed mb-3">
              {empire.description}
            </p>
            <div className="inline-flex items-center gap-2 text-sm text-ink-soft bg-white/80 backdrop-blur-sm px-4 py-2 rounded-full shadow-sticker">
              <Clock size={14} />
              <span className="font-bold">{empire.timePeriod}</span>
            </div>
          </motion.div>
        </div>
      </div>

      {/* Stories */}
      <div className="py-10 md:py-16">
        <div className="page-shell px-4 sm:px-6">
          {/* Signing in is only needed to open a story — the catalog is public. */}
          {initialized && !user && (
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              className="mb-8 overflow-hidden rounded-card border-2 border-saffron/25 bg-white p-5 sm:p-6 shadow-sticker-lg"
            >
              <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                <div className="flex items-start gap-4">
                  <motion.div
                    className="shrink-0"
                    animate={{ y: [0, -5, 0] }}
                    transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
                  >
                    <StoryOwl size={56} pose="wave" />
                  </motion.div>
                  <div>
                    <h3 className="font-baloo text-lg font-extrabold text-ink">
                      Browse freely — sign in to read
                    </h3>
                    <p className="mt-1 max-w-xl text-sm leading-relaxed text-ink-soft">
                      Every story from {empire.name} is listed below. A free reader account opens
                      them and saves your progress.
                    </p>
                    <p className="mt-2 text-xs leading-relaxed text-ink-soft">
                      Readers under 18 should ask a parent or guardian before creating an account.
                    </p>
                  </div>
                </div>
                <div className="flex shrink-0 flex-col gap-2 sm:min-w-40">
                  <Link
                    href={`/auth/login/?redirect=${encodeURIComponent(`/empires/${empireId}/`)}`}
                    className="inline-flex items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-saffron to-[#E68A2E] px-5 py-3 text-sm font-bold text-white shadow-sticker transition hover:shadow-sticker-lg"
                  >
                    <LogIn size={16} />
                    Sign in
                  </Link>
                  <Link
                    href={`/auth/register/?redirect=${encodeURIComponent(`/empires/${empireId}/`)}`}
                    className="inline-flex items-center justify-center rounded-2xl border-2 border-saffron/25 bg-cream px-5 py-3 text-sm font-bold text-ink-soft transition hover:border-saffron/50"
                  >
                    Create account
                  </Link>
                </div>
              </div>
            </motion.div>
          )}

          <div className="flex items-center justify-between mb-6 flex-wrap gap-3">
            <div className="flex items-center gap-3">
              <motion.div
                animate={{ y: [0, -4, 0] }}
                transition={{ duration: 2.5, repeat: Infinity, ease: "easeInOut" }}
              >
                <StoryOwl size={44} pose="point" />
              </motion.div>
              <h2 className="font-baloo text-xl sm:text-2xl font-extrabold text-ink">Stories</h2>
            </div>
            {!loading && stories.length > 0 && (
              <motion.span
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="text-sm font-semibold text-ink-soft bg-sunshine-soft px-3 py-1 rounded-full shadow-sticker-sunshine"
              >
                {visibleStories.length === stories.length
                  ? `${stories.length} ${stories.length === 1 ? "story" : "stories"}`
                  : `${visibleStories.length} of ${stories.length}`}
              </motion.span>
            )}
          </div>

          {/* Continue reading */}
          {continueStory && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="mb-6"
            >
              <Link
                href={`/empires/${empireId}/story/${continueStory.id}/`}
                className="group flex items-center gap-4 rounded-card border-2 p-4 sm:p-5 shadow-sticker transition-all hover:shadow-sticker-lg"
                style={{ borderColor: empire.color + "66", backgroundColor: empire.color + "0F" }}
              >
                <div
                  className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl text-white shadow-sticker"
                  style={{ backgroundColor: empire.color }}
                >
                  <BookOpen size={22} />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="text-[11px] font-bold uppercase tracking-wide text-ink-soft">
                    Continue reading
                  </p>
                  <p className="truncate font-baloo text-base font-bold text-ink">
                    {continueStory.title}
                  </p>
                  <StoryProgressBar
                    page={progress[continueStory.id]?.page ?? 0}
                    total={progress[continueStory.id]?.total || pageTotal(continueStory)}
                    color={empire.color || "#FF9933"}
                  />
                </div>
                <ChevronRight
                  size={20}
                  className="shrink-0 text-ink-soft transition-transform group-hover:translate-x-1"
                />
              </Link>
            </motion.div>
          )}

          {/* Search + filters */}
          {!loading && !error && stories.length > 0 && (
            <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center">
              <div className="relative flex-1">
                <Search
                  size={17}
                  className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-ink-soft"
                />
                <input
                  type="search"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Search these stories…"
                  aria-label="Search stories"
                  className="w-full rounded-2xl border-2 border-stone-200 bg-white py-2.5 pl-11 pr-10 text-sm text-ink shadow-sticker outline-none transition focus:border-saffron/60"
                />
                {query && (
                  <button
                    onClick={() => setQuery("")}
                    aria-label="Clear search"
                    className="absolute right-3 top-1/2 -translate-y-1/2 rounded-full p-1 text-ink-soft transition hover:bg-stone-100"
                  >
                    <X size={15} />
                  </button>
                )}
              </div>
              {hydrated && (
                <div className="flex flex-wrap gap-2" role="group" aria-label="Filter stories">
                  {FILTER_LABELS.map((f) => {
                    const active = filter === f.id;
                    return (
                      <button
                        key={f.id}
                        onClick={() => setFilter(f.id)}
                        aria-pressed={active}
                        className={`rounded-full border-2 px-3.5 py-1.5 text-xs font-bold transition ${
                          active
                            ? "border-transparent text-white shadow-sticker"
                            : "border-stone-200 bg-white text-ink-soft hover:border-stone-300"
                        }`}
                        style={active ? { backgroundColor: empire.color } : undefined}
                      >
                        {f.label}
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          )}

          <AnimatePresence mode="wait">
            {loading && (
              <motion.div
                key="loading"
                exit={{ opacity: 0, transition: { duration: 0.25 } }}
                className="flex flex-col items-center gap-4 py-8"
              >
                <LoadingDuel tint={empire.color} caption="Gathering the stories…" />
                <p className="font-baloo text-sm md:text-lg font-bold text-ink-soft max-w-xs md:max-w-md text-center px-4">
                  The owl and panda are fetching tales from <span className="text-saffron">{empire.name}</span>…
                </p>
              </motion.div>
            )}

            {error && !loading && (
              <motion.div
                key="error"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0 }}
                className="text-center py-16"
              >
                <motion.div
                  initial={{ scale: 0.8, opacity: 0 }}
                  animate={{ scale: 1, opacity: 1 }}
                  transition={{ type: "spring", stiffness: 200, damping: 14 }}
                  className="mx-auto mb-4"
                >
                  <StoryOwl size={72} pose="oops" />
                </motion.div>
                <p className="text-ink mb-3 font-baloo text-lg font-bold">Hmm, the stories got lost in the archives.</p>
                <button
                  onClick={() => window.location.reload()}
                  className="inline-flex items-center gap-2 px-5 py-2.5 rounded-2xl bg-saffron text-white text-sm font-bold shadow-sticker hover:shadow-sticker-lg transition"
                >
                  <RefreshCw size={16} />
                  Try again
                </button>
              </motion.div>
            )}

            {!loading && !error && stories.length === 0 && (
              <motion.div
                key="empty"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0 }}
                className="text-center py-20"
              >
                <motion.div
                  className="mx-auto mb-4 inline-block"
                  animate={{ y: [0, -6, 0] }}
                  transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
                >
                  <StoryOwl size={80} pose="read" />
                </motion.div>
                <h3 className="font-baloo text-xl font-bold text-ink mb-2">No stories yet</h3>
                <p className="text-ink-soft max-w-md mx-auto text-sm mb-4">
                  Our AI storyteller is still writing tales from this empire. Check back soon for new adventures!
                </p>
                <div className="flex justify-center">
                  <SpeechBubble color="sunshine" tail="bottom-left">
                    Come back soon for new tales!
                  </SpeechBubble>
                </div>
              </motion.div>
            )}

            {!loading && !error && stories.length > 0 && visibleStories.length === 0 && (
              <motion.div
                key="no-matches"
                initial={{ opacity: 0, scale: 0.96 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0 }}
                className="text-center py-16"
              >
                <StoryOwl size={72} pose="oops" />
                <h3 className="font-baloo mt-4 text-lg font-bold text-ink">
                  Nothing here yet
                </h3>
                <p className="mx-auto mt-1 max-w-md text-sm text-ink-soft">
                  No stories match your search and filter.
                </p>
                <button
                  onClick={() => {
                    setQuery("");
                    setFilter("all");
                  }}
                  className="mt-4 rounded-2xl bg-saffron px-5 py-2.5 text-sm font-bold text-white shadow-sticker transition hover:shadow-sticker-lg"
                >
                  Clear search and filters
                </button>
              </motion.div>
            )}

            {!loading && !error && visibleStories.length > 0 && (
              <motion.div
                key="stories"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 0.4 }}
                className="grid grid-cols-1 2xl:grid-cols-2 4xl:grid-cols-3 gap-4 sm:gap-5"
              >
                {visibleStories.map((story, i) => {
                  const storyHref = `/empires/${empireId}/story/${story.id}/`;
                  const crayonColor = CRAYON_PALETTE[i % CRAYON_PALETTE.length];
                  const hasImage = !!(story.imageUrls && story.imageUrls.length > 0);
                  const firstLetter = story.title?.[0]?.toUpperCase() || "📖";
                  const status = statusOf(story);
                  const total = progress[story.id]?.total || pageTotal(story);
                  const readTime = story.estimatedReadTimeMin;

                  const cardContent = (
                    <>
                      {/* Thumbnail — crayon letter fallback */}
                      <div
                        className="shrink-0 w-full md:w-44 h-32 rounded-2xl flex items-center justify-center text-white font-extrabold text-5xl font-baloo shadow-sticker overflow-hidden relative"
                        style={{ background: hasImage ? empire.color : `linear-gradient(135deg, ${crayonColor}, ${crayonColor}CC)` }}
                      >
                        {hasImage && story.imageUrls ? (
                          <img
                            src={story.imageUrls[0]}
                            alt={story.title}
                            className="absolute inset-0 w-full h-full object-cover opacity-60"
                            loading="lazy"
                            onError={(e) => {
                              (e.target as HTMLImageElement).style.display = "none";
                            }}
                          />
                        ) : null}
                        <div className="relative z-10 flex flex-col items-center gap-1">
                          {hasImage ? (
                            <BookOpen size={28} opacity={0.9} />
                          ) : (
                            <span style={{ textShadow: "2px 2px 0 rgba(0,0,0,0.15)" }}>{firstLetter}</span>
                          )}
                          <span className="text-xs font-bold opacity-90 bg-black/20 px-2 py-0.5 rounded-full">
                            {pageTotal(story)} pages
                          </span>
                        </div>
                      </div>

                      <div className="flex-1 min-w-0 flex flex-col">
                        <div className="flex items-start justify-between gap-3">
                          <div className="min-w-0">
                            <h3
                              className="font-baloo text-base sm:text-lg font-bold text-ink group-hover:text-[var(--hover-color)] transition-colors truncate"
                              style={{ "--hover-color": empire.color } as React.CSSProperties}
                            >
                              {story.title}
                            </h3>
                            {story.subtitle && (
                              <p className="text-sm text-ink-soft mt-0.5 truncate">{story.subtitle}</p>
                            )}
                          </div>
                          {status === "finished" && (
                            <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-mint-soft px-2.5 py-1 text-[11px] font-bold text-mint-ink">
                              <CheckCircle2 size={12} />
                              Finished
                            </span>
                          )}
                        </div>

                        {story.summary && (
                          <p className="text-sm text-ink-soft mt-2 line-clamp-2 leading-relaxed">
                            {story.summary}
                          </p>
                        )}

                        {/* Page count already sits on the thumbnail — this row
                            carries reading time and progress instead. */}
                        <div className="mt-auto pt-3">
                          {status === "reading" ? (
                            <StoryProgressBar
                              page={progress[story.id]?.page ?? 0}
                              total={total}
                              color={empire.color || "#FF9933"}
                            />
                          ) : (
                            <div className="flex items-center gap-3 text-xs text-ink-soft">
                              {readTime ? (
                                <span className="inline-flex items-center gap-1 font-semibold">
                                  <Clock size={12} />
                                  {readTime} min read
                                </span>
                              ) : null}
                              {status === "unread" && hydrated && (
                                <span className="font-semibold opacity-70">Not started</span>
                              )}
                            </div>
                          )}
                        </div>
                      </div>

                      {/* "Read me!" pill that slides in on hover */}
                      <motion.div
                        className="shrink-0 self-center hidden md:flex items-center gap-1.5 px-3 py-2 rounded-full text-xs font-bold text-white shadow-sticker opacity-0 group-hover:opacity-100"
                        style={{ backgroundColor: empire.color }}
                        initial={false}
                        whileHover={{ scale: 1.1 }}
                      >
                        <span>{status === "reading" ? "Continue" : "Read me!"}</span>
                        <ChevronRight size={14} />
                      </motion.div>
                    </>
                  );

                  return (
                    <motion.div
                      key={story.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: Math.min(i, 6) * 0.05, type: "spring", stiffness: 240, damping: 20 }}
                      whileHover={{ scale: 1.01, y: -2, rotate: -0.3 }}
                      whileTap={{ scale: 0.99 }}
                    >
                      {user ? (
                        <Link
                          href={storyHref}
                          className="group flex flex-col md:flex-row gap-4 sm:gap-5 rounded-card border-2 border-stone-200 bg-white p-4 sm:p-5 shadow-sticker hover:shadow-sticker-lg hover:border-[var(--hover-border)] transition-all duration-300"
                          style={{ "--hover-border": empire.color + "55" } as React.CSSProperties}
                        >
                          {cardContent}
                        </Link>
                      ) : (
                        <Link
                          href={`/auth/login/?redirect=${encodeURIComponent(storyHref)}`}
                          className="group flex flex-col md:flex-row gap-4 sm:gap-5 rounded-card border-2 border-stone-200 bg-white p-4 sm:p-5 shadow-sticker hover:shadow-sticker-lg hover:border-[var(--hover-border)] transition-all duration-300 relative overflow-hidden"
                          style={{ "--hover-border": empire.color + "55" } as React.CSSProperties}
                        >
                          {cardContent}
                          <div className="absolute inset-0 bg-cream/70 backdrop-blur-[2px] flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                            <span
                              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-2xl text-sm font-bold text-white shadow-sticker-lg"
                              style={{ backgroundColor: empire.color }}
                            >
                              Sign in to Read
                              <ChevronRight size={16} />
                            </span>
                          </div>
                        </Link>
                      )}
                    </motion.div>
                  );
                })}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </main>
  );
}
