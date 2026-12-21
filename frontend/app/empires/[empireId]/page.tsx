"use client";

import { useParams } from "next/navigation";
import { useEffect, useMemo, useState, useSyncExternalStore } from "react";
import Image from "next/image";
import Link from "next/link";
import { Compass, Feather, Play, RefreshCw } from "lucide-react";
import type { Story } from "@/types";
import { empires } from "@/lib/empires";
import { api, getCachedEmpireDetail, prefetchStory } from "@/lib/api";
import { pageTotal, type StoryStatus } from "@/lib/stories";
import { cn } from "@/lib/utils";
import { useAuthStore } from "@/stores/authStore";
import { useReaderStore } from "@/stores/readerStore";
import { useNavigationProgress } from "@/components/ui/NavigationProgress";
import { Button, buttonVariants } from "@/components/ui/button";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { StoryCard } from "@/components/stories/StoryCard";
import { EmpireHero } from "@/components/empires/EmpireHero";
import { LibrarySearch } from "@/components/empires/LibrarySearch";

type StoryFilter = "all" | StoryStatus;

const FILTER_LABELS: { id: StoryFilter; label: string }[] = [
  { id: "all", label: "All" },
  { id: "unread", label: "Unread" },
  { id: "reading", label: "In progress" },
  { id: "finished", label: "Finished" },
];

export default function EmpireDetailPage() {
  const params = useParams<{ empireId: string }>();
  const empireId = params?.empireId;
  const empire = empires.find((e) => e.id === empireId);
  const { user, initialized } = useAuthStore();

  const [stories, setStories] = useState<Story[]>([]);
  // Starts true so the first paint is the loader, not a false "no stories".
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);
  const [details, setDetails] = useState<{ overview?: string; capital?: string }>({});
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

  // Single lightweight call (`summary=true` omits 750+ KB of full-book prose)
  // that returns both the empire overview/capital and all shelf story cards.
  // Hydrate immediately from client cache on mount when available so repeat
  // visits paint in 0 ms with zero "Counting..." / "Fetching..." spinner.
  useEffect(() => {
    if (!empireId) return;

    let cancelled = false;
    const key = `empire-stories-${empireId}`;

    const applyPayload = (data: { empire?: { overview?: string; capital?: string[] | string }; stories?: Story[] }) => {
      if (data.stories) setStories(data.stories);
      if (data.empire) {
        const { overview, capital } = data.empire;
        setDetails({
          overview: overview?.trim() || undefined,
          capital: Array.isArray(capital) ? capital.filter(Boolean).join(", ") : capital?.trim() || undefined,
        });
      }
    };

    const cached = getCachedEmpireDetail(empireId);
    if (cached?.stories) {
      applyPayload(cached);
      // Synchronous on purpose: a cache hit should paint the shelf on the first commit, not after a spinner.
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setLoading(false);
    } else {
      start(key);
      setLoading(true);
    }

    const fetchEmpireAndStories = async () => {
      try {
        setError("");
        const data = await api.getEmpire(empireId, true);
        if (cancelled) return;
        applyPayload(data);
      } catch (err) {
        if (cancelled) return;
        if (!cached?.stories) {
          setError("We could not load the stories.");
        }
        console.error(err);
      } finally {
        if (!cancelled) {
          setLoading(false);
          done(key);
        }
      }
    };
    fetchEmpireAndStories();
    return () => {
      cancelled = true;
      done(key);
    };
  }, [empireId, attempt, start, done]);


  if (!empire) {
    return (
      <main className="flex flex-1 items-center bg-limewash">
        <div className="page-shell px-4 py-24 sm:px-6">
          <h1 className="text-display-2 text-ink">Empire not found</h1>
          <p className="mt-4 max-w-[60ch] text-[1.0625rem] text-ink-soft">
            There is no empire at this address. It may have been renamed.
          </p>
          <Link href="/empires/" className={cn(buttonVariants({ variant: "primary" }), "mt-6")}>
            Back to the library
          </Link>
        </div>
      </main>
    );
  }

  const selfHref = `/empires/${empireId}/`;
  const signedOut = initialized && !user;
  const overviewParagraphs = (details.overview || empire.description || "")
    .split(/\n\s*\n/)
    .map((p) => p.trim())
    .filter(Boolean);
  const ready = !loading && !error;
  const storyHref = (id: string) => `/empires/${empireId}/story/${id}/`;
  const loginHref = (redirect: string) => `/auth/login/?redirect=${encodeURIComponent(redirect)}`;
  // Chapter numbers follow the empire's own order, so filters never renumber.
  const chapterOf = new Map(stories.map((s, i) => [s.id, i + 1]));

  // The hero's one primary action. Until auth, saved progress and the list
  // have all settled, the slot is held open so the button never flashes
  // through the wrong label.
  const heroCta = (() => {
    if (error) return null;
    if (!initialized || !hydrated || loading) return { pending: true as const };
    if (stories.length === 0) return { href: "/empires/", label: "Explore other empires", play: false };
    if (!user) {
      return { href: loginHref(continueStory ? storyHref(continueStory.id) : selfHref), label: "Sign in to read", play: true };
    }
    if (continueStory) {
      const p = progress[continueStory.id];
      return {
        href: storyHref(continueStory.id),
        label: `Continue from page ${Math.max(1, p?.page ?? 1)}`,
        play: true,
        context: continueStory,
      };
    }
    const nextUnread = stories.find((s) => statusOf(s) === "unread");
    if (!nextUnread) return { href: storyHref(stories[0].id), label: "Read the first story again", play: true };
    return {
      href: storyHref(nextUnread.id),
      label: nextUnread.id === stories[0].id ? "Start the first story" : "Start the next story",
      play: true,
      context: nextUnread.id === stories[0].id ? undefined : nextUnread,
    };
  })();

  const heroActions = !heroCta ? null : "pending" in heroCta ? (
    <span className="block h-14 w-full max-w-[16rem] rounded-[0.875rem] bg-white/[0.06]" aria-hidden />
  ) : (
    <>
      <Link href={heroCta.href} className={buttonVariants({ variant: "primary", size: "lg" })}>
        {heroCta.play ? <Play className="size-5 fill-current" aria-hidden /> : <Compass className="size-5" aria-hidden />}
        {heroCta.label}
      </Link>
      {signedOut && stories.length > 0 ? (
        <Link
          href={`/auth/register/?redirect=${encodeURIComponent(selfHref)}`}
          className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "bg-indigo-night/45 backdrop-blur-sm")}
        >
          Create account
        </Link>
      ) : null}
      {"context" in heroCta && heroCta.context ? (
        <p className="min-w-0 text-[0.95rem] leading-snug text-on-dark-soft min-[420px]:ml-2">
          <span className="hud-label block text-turmeric">Chapter {String(chapterOf.get(heroCta.context.id) ?? 1).padStart(2, "0")}</span>
          <span className="mt-1 block truncate font-display text-[1.0625rem] font-semibold text-on-dark">{heroCta.context.title}</span>
        </p>
      ) : null}
    </>
  );

  const facts: { label: string; value: string }[] = [
    ...(empire.timePeriod ? [{ label: "Years", value: empire.timePeriod }] : []),
    { label: "Region", value: empire.region },
    ...(details.capital ? [{ label: "Capital", value: details.capital }] : []),
    {
      label: "Stories",
      value: loading ? "Counting…" : error ? "Unavailable" : stories.length ? `${stories.length} to read` : "On the way",
    },
  ];

  return (
    <main className="flex-1 bg-limewash">
      <EmpireHero
        empire={empire}
        actions={heroActions}
        footnote={
          signedOut && stories.length > 0 ? (
            <p>
              Browsing is free. Sign in to open a story and keep your place. Readers under 18 should ask a parent or
              guardian before creating an account.
            </p>
          ) : null
        }
      />

      <div className="page-shell px-4 pb-20 sm:px-6 md:pb-28">
        <section aria-labelledby="facts-heading" className="relative z-10 -mt-2">
          <h2 id="facts-heading" className="sr-only">
            At a glance
          </h2>
          <dl className="grid grid-cols-2 overflow-hidden rounded-[var(--radius-card)] border border-white/10 bg-paper/70 backdrop-blur-sm lg:grid-cols-4">
            {facts.map((f) => (
              <div
                key={f.label}
                className="min-w-0 border-white/10 px-5 py-4 max-lg:[&:nth-child(n+3)]:border-t max-lg:[&:nth-child(even)]:border-l lg:[&+&]:border-l sm:px-6 sm:py-5 3xl:px-8 3xl:py-6"
              >
                <dt className="text-[0.8125rem] font-semibold text-ink-faint">{f.label}</dt>
                <dd className="mt-1 break-words font-display text-[1.125rem] font-semibold leading-snug text-ink sm:text-[1.25rem] 3xl:text-[1.4rem]">
                  {f.value}
                </dd>
              </div>
            ))}
          </dl>
        </section>

        <section aria-labelledby="about-heading" className="mt-14 md:mt-20">
          <h2 id="about-heading" className="text-display-3 text-ink">
            About this empire
          </h2>
          <div className="mt-5 max-w-[70ch] space-y-4 text-[1.0625rem] leading-[1.7] text-ink-soft md:text-[1.1875rem] 3xl:text-[1.3rem]">
            {overviewParagraphs.map((p, i) => (
              <p key={i} className={i === 0 ? "text-ink" : undefined}>
                {p}
              </p>
            ))}
          </div>
        </section>

        <section aria-labelledby="stories-heading" className="mt-16 border-t border-line pt-12 md:mt-24 md:pt-16">
          <div className="flex flex-wrap items-end justify-between gap-x-8 gap-y-6">
            <div>
              <p className="hud-label text-turmeric">
                {ready && stories.length > 0
                  ? visibleStories.length === stories.length
                    ? `${String(stories.length).padStart(2, "0")} chapters`
                    : `${String(visibleStories.length).padStart(2, "0")} / ${String(stories.length).padStart(2, "0")} shown`
                  : "Chapter select"}
              </p>
              <h2 id="stories-heading" className="text-display-2 mt-3 text-ink">
                Choose a story
              </h2>
            </div>

            {ready && stories.length > 0 ? (
              <div className="flex w-full flex-col gap-4 lg:w-auto lg:flex-row lg:items-center lg:gap-6">
                {hydrated ? (
                  <div className="flex flex-wrap gap-2" role="group" aria-label="Filter stories by progress">
                    {FILTER_LABELS.map((f) => {
                      const active = filter === f.id;
                      return (
                        <button
                          key={f.id}
                          type="button"
                          onClick={() => setFilter(f.id)}
                          aria-pressed={active}
                          className={cn(
                            "inline-flex h-11 items-center rounded-full px-4 text-[0.95rem] font-semibold transition-colors",
                            active
                              ? "bg-turmeric text-on-gold"
                              : "border border-white/15 bg-white/[0.04] text-ink hover:border-white/35 hover:bg-white/10",
                          )}
                        >
                          {f.label}
                        </button>
                      );
                    })}
                  </div>
                ) : null}
                <LibrarySearch
                  value={query}
                  onChange={setQuery}
                  label="Search these stories"
                  placeholder="Search these stories"
                  className="w-full lg:w-[22rem] 3xl:w-[28rem]"
                />
              </div>
            ) : null}
          </div>

          <div className="mt-10">
            {loading ? (
              <LeafLoader label="Fetching the stories…" className="py-20" />
            ) : error ? (
              <div className="py-16">
                <p className="text-display-3 text-ink">{error}</p>
                <p className="mt-2 max-w-[60ch] text-[1.0625rem] text-ink-soft">
                  The connection may have dropped. Check it and try again.
                </p>
                <Button variant="outline" className="mt-6" onClick={() => setAttempt((n) => n + 1)}>
                  <RefreshCw aria-hidden />
                  Try again
                </Button>
              </div>
            ) : stories.length === 0 ? (
              <ComingSoon empire={empire} />
            ) : visibleStories.length === 0 ? (
              <div className="rounded-[var(--radius-card)] border border-dashed border-white/15 px-6 py-14 text-center sm:px-10">
                <h3 className="text-display-3 text-ink">No stories match</h3>
                <p className="mx-auto mt-2 max-w-[60ch] text-[1.0625rem] text-ink-soft">
                  Nothing matches that search and filter. Clear them to see all {stories.length} stories.
                </p>
                <Button
                  variant="outline"
                  className="mt-6"
                  onClick={() => {
                    setQuery("");
                    setFilter("all");
                  }}
                >
                  Clear search and filters
                </Button>
              </div>
            ) : (
              <ul className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 lg:gap-6 2xl:grid-cols-4 3xl:gap-8 4xl:grid-cols-5">
                {visibleStories.map((story) => {
                  const p = progress[story.id];
                  return (
                    <li key={story.id}>
                      <StoryCard
                        story={story}
                        href={user ? storyHref(story.id) : loginHref(storyHref(story.id))}
                        status={statusOf(story)}
                        page={p?.page}
                        total={p?.total || pageTotal(story)}
                        locked={!user}
                        showStatus={hydrated}
                        onPrefetch={() => prefetchStory(story.id)}
                        chapter={chapterOf.get(story.id)}
                      />
                    </li>
                  );
                })}
              </ul>
            )}
          </div>
        </section>
      </div>
    </main>
  );
}

/** An empire whose stories are still being written: say so, and point somewhere with stories. */
function ComingSoon({ empire }: { empire: { name: string; imageUrl?: string; color?: string } }) {
  return (
    <div className="film-grain relative isolate overflow-hidden rounded-[var(--radius-card)] border border-white/10 bg-indigo-night">
      <div className="absolute inset-0 -z-10" aria-hidden>
        {empire.imageUrl ? (
          <Image
            src={empire.imageUrl}
            alt=""
            fill
            sizes="(min-width: 1800px) 92vw, 100vw"
            className="object-cover object-[center_35%] opacity-45 blur-[2px] saturate-[0.7]"
          />
        ) : null}
        <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(6,6,8,0.95)_0%,rgba(6,6,8,0.8)_45%,rgba(6,6,8,0.5)_100%)] max-md:bg-[rgba(6,6,8,0.82)]" />
        <div
          className="absolute -bottom-1/2 -left-[10%] size-[70%] rounded-full opacity-30 blur-[110px]"
          style={{ backgroundColor: empire.color || "#F2B441" }}
        />
      </div>
      <div className="relative z-10 flex flex-col items-start px-6 py-12 sm:px-10 md:py-16 3xl:px-14 3xl:py-20">
        <p className="hud-label flex items-center gap-2 text-turmeric">
          <Feather className="size-4" aria-hidden />
          In the writing room
        </p>
        <h3 className="text-display-3 mt-4 max-w-[24ch] text-on-dark">Stories from the {empire.name} are still being written</h3>
        <p className="mt-4 max-w-[60ch] text-[1.0625rem] leading-relaxed text-on-dark-soft">
          Each empire gets its own set of illustrated stories, researched and written one at a time. These are not
          ready yet. Until they are, other empires have stories you can open today.
        </p>
        <Link
          href="/empires/"
          className={cn(buttonVariants({ variant: "outline-dark", size: "md" }), "mt-7 bg-indigo-night/45 backdrop-blur-sm")}
        >
          See every empire
        </Link>
      </div>
    </div>
  );
}
