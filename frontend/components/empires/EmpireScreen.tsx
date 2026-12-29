"use client";

import { useEffect, useMemo, useState, useSyncExternalStore } from "react";
import Image from "next/image";
import Link from "next/link";
import { Feather, RefreshCw } from "lucide-react";
import type { Empire, Story } from "@/types";
import { api, getCachedEmpireDetail, prefetchStory } from "@/lib/api";
import { storyCover, type StoryStatus } from "@/lib/stories";
import { cn } from "@/lib/utils";
import { useReaderStore } from "@/stores/readerStore";
import { useNavigationProgress } from "@/components/ui/NavigationProgress";
import { Button, buttonVariants } from "@/components/ui/button";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { StoryArc } from "@/components/stories/StoryArc";
import { StoryDeck } from "@/components/stories/StoryDeck";
import { usePhone } from "@/hooks/usePhone";
import { EmpireHero, empireFacts } from "@/components/empires/EmpireHero";
import { shouldTravel, useTravelStore } from "@/stores/travelStore";
import { useSay, useTitled } from "@/stores/languageStore";

export function EmpireScreen({ empire }: { empire: Empire }) {
  const say = useSay();
  const empireId = empire.id;

  const [fetched, setStories] = useState<Story[]>([]);
  const titled = useTitled();
  const stories = useMemo(() => fetched.map(titled), [fetched, titled]);
  // Starts true so the first paint is the loader, not a false "no stories".
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);
  const [details, setDetails] = useState<{ overview?: string; capital?: string }>({});
  // Null until the reader moves the arc; until then it rests on the story to read next.
  const [picked, setPicked] = useState<number | null>(null);
  const phone = usePhone();
  const depart = useTravelStore((s) => s.depart);
  const arrive = useTravelStore((s) => s.arrive);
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

  // Where the arc rests on arrival: the story in progress, else the next unread.
  const restingIndex = useMemo(() => {
    const reading = stories.findIndex((s) => statusOf(s) === "reading");
    if (reading >= 0) return reading;
    return Math.max(0, stories.findIndex((s) => statusOf(s) === "unread"));
  }, [stories, statusOf]);

  // The painting is on screen: let the travel picture lift.
  useEffect(() => arrive(), [arrive]);

  // Single lightweight call (`summary=true` omits 750+ KB of full-book prose)
  // that returns both the empire overview/capital and all shelf story cards.
  // Hydrate immediately from client cache on mount when available so repeat
  // visits paint in 0 ms with zero "Counting..." / "Fetching..." spinner.
  useEffect(() => {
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

  const overviewParagraphs = (details.overview || empire.description || "")
    .split(/\n\s*\n/)
    .map((p) => say(p.trim()))
    .filter(Boolean);
  const storyHref = (story: Story) => `/empires/${empireId}/story/${story.id}/`;
  const actionOf = (story: Story) => {
    const status = statusOf(story);
    // A new story starts with its opening; one already begun goes straight back to the page.
    const page = status === "reading" ? Math.max(1, progress[story.id]?.page ?? 1) : 1;
    const href = status === "unread" ? storyHref(story) : `${storyHref(story)}?page=${page}`;
    return {
      href,
      label: status === "reading" ? say("Continue from part {0}", page) : status === "finished" ? say("Read it again") : say("Read this story"),
    };
  };
  const openStory = (event: React.MouseEvent, story: Story, cover: HTMLImageElement | null) => {
    const image = cover?.currentSrc || storyCover(story);
    if (!cover || !image || !shouldTravel(event)) return;
    event.preventDefault();
    prefetchStory(story.id);
    depart({ href: actionOf(story).href, image, origin: { kind: "rect", rect: cover.getBoundingClientRect() } });
  };

  // What stands where the stories go until there are some. Null once there are.
  const waiting = loading || !hydrated ? (
    <LeafLoader label={say("Fetching the stories")} className="py-24" onDark />
  ) : error ? (
    <div className="mx-auto max-w-[36rem] rounded-[var(--radius-card)] bg-indigo-night/85 px-6 py-10 text-center">
      <h2 className="text-display-3">{say(error)}</h2>
      <p className="mt-2 text-[1.0625rem] text-on-dark-soft">{say("The connection may have dropped. Check it and try again.")}</p>
      <Button variant="outline" className="mt-6" onClick={() => setAttempt((n) => n + 1)}>
        <RefreshCw aria-hidden />
        {say("Try again")}
      </Button>
    </div>
  ) : stories.length === 0 ? (
    <ComingSoon empire={empire} />
  ) : null;

  return (
    <main
      className="flex-1 bg-limewash light:bg-[var(--floor)]"
      // By day each empire stands on a pale wash of its own dye.
      style={{ "--floor": `color-mix(in srgb, ${empire.color || "#FFB627"} 17%, #F6FBFB)` } as React.CSSProperties}
    >
      {/* The server cannot tell a phone from a laptop, so it sends both. */}
      <div className="hidden phone:block">
        <StoryDeck
          empire={empire}
          facts={empireFacts(empire, details.capital, say)}
          about={overviewParagraphs}
          stories={phone && !waiting ? stories : []}
          active={phone}
          next={restingIndex}
          statusOf={statusOf}
          actionOf={actionOf}
          onOpen={openStory}
          onNear={(story) => prefetchStory(story.id)}
        >
          {waiting}
        </StoryDeck>
      </div>
      {phone ? null : <div className="phone:hidden">
      <EmpireHero empire={empire} capital={details.capital}>
        <section aria-label={say("Stories from the {0}", empire.name)}>
          {waiting ?? (
            <>
              <h2 className="sr-only">{say("Choose a story")}</h2>
              <StoryArc
                stories={stories}
                index={Math.min(picked ?? restingIndex, stories.length - 1)}
                onIndex={setPicked}
                statusOf={statusOf}
                actionOf={actionOf}
                onOpen={openStory}
                onNear={(story) => prefetchStory(story.id)}
              />
            </>
          )}
        </section>
      </EmpireHero>
      </div>}

      <section aria-labelledby="about-heading" className="page-shell phone:hidden px-4 pb-20 pt-14 sm:px-6 md:pb-28 md:pt-20">
        <div className="grid gap-x-16 gap-y-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,2fr)]">
          <h2 id="about-heading" className="text-display-2 text-ink">
            {say("The real {0}", empire.name)}
          </h2>
          <div className="max-w-[66ch] space-y-4 text-[1.1875rem] leading-[1.7] text-ink 3xl:text-[1.4rem]">
            {overviewParagraphs.map((p, i) => (
              <p key={i}>{p}</p>
            ))}
          </div>
        </div>
      </section>
    </main>
  );
}

/** An empire whose stories are still being written: say so, and point somewhere with stories. */
function ComingSoon({ empire }: { empire: { name: string; imageUrl?: string; color?: string } }) {
  const say = useSay();
  return (
    <div className="over-art film-grain relative isolate overflow-hidden rounded-[var(--radius-card)] border border-tint/10 bg-indigo-night">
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
        <div className="absolute inset-0 bg-[linear-gradient(90deg,rgb(var(--shade)/0.95)_0%,rgb(var(--shade)/0.8)_45%,rgb(var(--shade)/0.5)_100%)] max-md:bg-[rgb(var(--shade)/0.82)]" />
        <div
          className="absolute -bottom-1/2 -left-[10%] size-[70%] rounded-full opacity-30 blur-[110px]"
          style={{ backgroundColor: empire.color || "#FFB627" }}
        />
      </div>
      <div className="relative z-10 flex flex-col items-start px-6 py-12 sm:px-10 md:py-16 3xl:px-14 3xl:py-20">
        <Feather className="size-7 text-gold-ink" aria-hidden />
        <h3 className="text-display-3 mt-4 max-w-[24ch] text-on-dark">{say("Stories from the {0} are still being written", empire.name)}</h3>
        <p className="mt-4 max-w-[60ch] text-[1.0625rem] leading-relaxed text-on-dark-soft">
          {say("Each empire gets its own set of illustrated stories, researched and written one at a time. These are not ready yet. Until they are, other empires have stories you can open today.")}
        </p>
        <Link
          href="/empires/"
          className={cn(buttonVariants({ variant: "outline-dark", size: "md" }), "mt-7 bg-indigo-night/45 backdrop-blur-sm")}
        >
          {say("See every empire")}
        </Link>
      </div>
    </div>
  );
}
