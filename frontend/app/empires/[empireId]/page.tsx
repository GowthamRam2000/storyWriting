"use client";

import { useParams } from "next/navigation";
import { useEffect, useMemo, useState, useSyncExternalStore } from "react";
import Image from "next/image";
import Link from "next/link";
import { RefreshCw } from "lucide-react";
import type { Story } from "@/types";
import { empires } from "@/lib/empires";
import { apiUrl } from "@/lib/backend-url";
import { pageTotal, type StoryStatus } from "@/lib/stories";
import { cn } from "@/lib/utils";
import { useAuthStore } from "@/stores/authStore";
import { useReaderStore } from "@/stores/readerStore";
import { useNavigationProgress } from "@/components/ui/NavigationProgress";
import { Button, buttonVariants } from "@/components/ui/button";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { StoryCard } from "@/components/stories/StoryCard";
import { EmpireHero } from "@/components/empires/EmpireHero";
import { ContinueReadingCard } from "@/components/empires/ContinueReadingCard";
import { LibrarySearch } from "@/components/empires/LibrarySearch";

interface StoriesResponse {
  items?: Story[];
  stories?: Story[];
}

/** The detail endpoint wraps the record: `{ empire: {...} }`. */
interface EmpireDetailResponse {
  empire?: { overview?: string; capital?: string[] | string };
}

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
        setError("We could not load the stories.");
        console.error(err);
      } finally {
        if (!cancelled) {
          setLoading(false);
          done(key);
        }
      }
    };
    fetchStories();
    return () => {
      cancelled = true;
      done(key);
    };
  }, [empireId, attempt, start, done]);

  // The longer overview and capital are optional extras; the static
  // description stands in if this request fails or is slow.
  useEffect(() => {
    if (!empireId) return;
    let cancelled = false;
    fetch(apiUrl(`/empires/${empireId}`))
      .then((res) => (res.ok ? (res.json() as Promise<EmpireDetailResponse>) : null))
      .then((data) => {
        if (cancelled || !data?.empire) return;
        const { overview, capital } = data.empire;
        setDetails({
          overview: overview?.trim() || undefined,
          capital: Array.isArray(capital) ? capital.filter(Boolean).join(", ") : capital?.trim() || undefined,
        });
      })
      .catch(() => {
        /* fall back to the static description */
      });
    return () => {
      cancelled = true;
    };
  }, [empireId]);

  if (!empire) {
    return (
      <main className="flex flex-1 items-center bg-limewash">
        <div className="page-shell px-4 py-24 sm:px-6">
          <h1 className="text-display-2 text-ink">Empire not found</h1>
          <p className="mt-4 max-w-[60ch] text-[1.0625rem] text-ink-soft">
            There is no empire at this address. It may have been renamed.
          </p>
          <Link href="/empires/" className={cn(buttonVariants({ variant: "indigo" }), "mt-6")}>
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
  const continueProgress = continueStory ? progress[continueStory.id] : undefined;

  return (
    <main className="flex-1 bg-limewash">
      <EmpireHero empire={empire} />

      {signedOut ? (
        <div className="border-b border-line bg-paper">
          <div className="page-shell flex flex-col gap-3 px-4 py-4 sm:px-6 md:flex-row md:items-center md:justify-between md:gap-6">
            <div className="min-w-0">
              <p className="text-[1.0625rem] font-semibold text-ink">
                Browsing is free. Sign in to open a story and keep your place.
              </p>
              <p className="mt-0.5 text-sm text-ink-soft">
                Readers under 18 should ask a parent or guardian before creating an account.
              </p>
            </div>
            <div className="flex shrink-0 flex-wrap gap-2">
              <Link
                href={`/auth/login/?redirect=${encodeURIComponent(selfHref)}`}
                className={buttonVariants({ variant: "primary" })}
              >
                Sign in
              </Link>
              <Link
                href={`/auth/register/?redirect=${encodeURIComponent(selfHref)}`}
                className={buttonVariants({ variant: "outline" })}
              >
                Create account
              </Link>
            </div>
          </div>
        </div>
      ) : null}

      <div className="page-shell px-4 py-14 sm:px-6 md:py-20">
        <div className="grid gap-10 lg:grid-cols-[minmax(0,1fr)_minmax(20rem,26rem)] lg:gap-16 3xl:grid-cols-[minmax(0,1fr)_30rem] 3xl:gap-24">
          <section aria-labelledby="about-heading">
            <h2 id="about-heading" className="text-display-3 text-ink">
              About this empire
            </h2>
            <div className="mt-5 max-w-[68ch] space-y-4 text-[1.0625rem] leading-[1.7] text-ink md:text-[1.1875rem] 3xl:text-[1.375rem]">
              {overviewParagraphs.map((p, i) => (
                <p key={i}>{p}</p>
              ))}
            </div>
          </section>

          <aside className="flex flex-col gap-6 lg:sticky lg:top-24 lg:self-start">
            <section
              aria-labelledby="facts-heading"
              className="rounded-[var(--radius-card)] border border-line bg-paper p-5 sm:p-6"
            >
              <h2 id="facts-heading" className="font-sans text-[0.95rem] font-semibold text-ink-soft">
                At a glance
              </h2>
              <dl className="mt-4 divide-y divide-line">
                {empire.timePeriod ? <Fact label="Years" value={empire.timePeriod} /> : null}
                <Fact label="Region" value={empire.region} />
                {details.capital ? <Fact label="Capital" value={details.capital} /> : null}
                <Fact
                  label="Stories"
                  value={
                    loading ? "Counting…" : error ? "Unavailable" : stories.length ? `${stories.length} to read` : "On the way"
                  }
                />
              </dl>
            </section>

            {continueStory ? (
              <ContinueReadingCard
                story={continueStory}
                href={
                  user
                    ? `/empires/${empireId}/story/${continueStory.id}/`
                    : `/auth/login/?redirect=${encodeURIComponent(`/empires/${empireId}/story/${continueStory.id}/`)}`
                }
                page={continueProgress?.page ?? 1}
                total={continueProgress?.total || pageTotal(continueStory)}
              />
            ) : null}
          </aside>
        </div>

        <section aria-labelledby="stories-heading" className="mt-16 border-t border-line pt-12 md:mt-24 md:pt-16">
          <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
            <h2 id="stories-heading" className="text-display-2 text-ink">
              Stories
            </h2>
            {ready && stories.length > 0 ? (
              <p className="text-[1.0625rem] text-ink-soft">
                {visibleStories.length === stories.length
                  ? `${stories.length} ${stories.length === 1 ? "story" : "stories"}`
                  : `${visibleStories.length} of ${stories.length}`}
              </p>
            ) : null}
          </div>

          {ready && stories.length > 0 ? (
            <div className="mt-8 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between lg:gap-8">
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
                            ? "bg-indigo text-on-dark"
                            : "border border-line bg-paper text-ink hover:border-ink-faint",
                        )}
                      >
                        {f.label}
                      </button>
                    );
                  })}
                </div>
              ) : (
                <div />
              )}
              <LibrarySearch
                value={query}
                onChange={setQuery}
                label="Search these stories"
                placeholder="Search these stories"
                className="w-full lg:max-w-md 3xl:max-w-lg"
              />
            </div>
          ) : null}

          <div className="mt-8">
            {loading ? (
              <LeafLoader label="Fetching the stories…" className="py-20" />
            ) : error ? (
              <div className="py-16">
                <p className="text-display-3 text-ink">{error}</p>
                <p className="mt-2 max-w-[60ch] text-[1.0625rem] text-ink-soft">
                  The connection may have dropped. Check it and try again.
                </p>
                <Button variant="indigo" className="mt-6" onClick={() => setAttempt((n) => n + 1)}>
                  <RefreshCw aria-hidden />
                  Try again
                </Button>
              </div>
            ) : stories.length === 0 ? (
              <div className="flex flex-col items-start gap-8 py-12 sm:flex-row sm:items-center">
                <div className="relative aspect-square w-40 shrink-0 sm:w-52">
                  <Image
                    src="/images/brand/palm-leaf-bundle.webp"
                    alt=""
                    fill
                    sizes="13rem"
                    className="object-contain"
                  />
                </div>
                <div>
                  <h3 className="text-display-3 text-ink">No stories here yet</h3>
                  <p className="mt-2 max-w-[60ch] text-[1.0625rem] text-ink-soft">
                    Stories from {empire.name} are still being written. Other empires have stories ready now.
                  </p>
                  <Link href="/empires/" className={cn(buttonVariants({ variant: "indigo" }), "mt-6")}>
                    Back to the library
                  </Link>
                </div>
              </div>
            ) : visibleStories.length === 0 ? (
              <div className="py-16">
                <h3 className="text-display-3 text-ink">No stories match</h3>
                <p className="mt-2 max-w-[60ch] text-[1.0625rem] text-ink-soft">
                  Nothing matches that search and filter. Clear them to see all {stories.length} stories.
                </p>
                <Button
                  variant="indigo"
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
              <div className="grid grid-cols-1 gap-4 sm:gap-5 xl:grid-cols-2 4xl:grid-cols-3">
                {visibleStories.map((story) => {
                  const storyHref = `/empires/${empireId}/story/${story.id}/`;
                  const p = progress[story.id];
                  return (
                    <StoryCard
                      key={story.id}
                      story={story}
                      href={user ? storyHref : `/auth/login/?redirect=${encodeURIComponent(storyHref)}`}
                      status={statusOf(story)}
                      page={p?.page}
                      total={p?.total || pageTotal(story)}
                      locked={!user}
                      showStatus={hydrated}
                    />
                  );
                })}
              </div>
            )}
          </div>
        </section>
      </div>
    </main>
  );
}

function Fact({ label, value }: { label: string; value: string }) {
  return (
    <div className="grid grid-cols-[6rem_1fr] gap-3 py-3 first:pt-0 last:pb-0">
      <dt className="text-[0.95rem] text-ink-soft">{label}</dt>
      <dd className="text-[1.0625rem] font-semibold text-ink">{value}</dd>
    </div>
  );
}
