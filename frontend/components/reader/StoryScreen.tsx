"use client";

import { useParams, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { ArrowLeft, RefreshCw } from "lucide-react";
import Link from "next/link";
import { useReducedMotion } from "framer-motion";
import BookReader from "@/components/reader/BookReader";
import { Story } from "@/types";
import { empires } from "@/lib/empires";
import { useUiStore } from "@/stores/uiStore";
import { api, getCachedStory } from "@/lib/api";
import { StageBackdrop, StageContent } from "@/components/reader/Stage";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { buttonVariants } from "@/components/ui/button";
import type { Empire } from "@/types";
import { useNavigationProgress } from "@/components/ui/NavigationProgress";
import { useTravelStore } from "@/stores/travelStore";
import { cn } from "@/lib/utils";
import { useStoryInLanguage } from "@/hooks/useStoryInLanguage";
import { useLanguageStore, useSay } from "@/stores/languageStore";

const LOADING_PHRASES = [
  "Opening the story",
  "Gathering the pages",
  "Lighting the lamps",
  "Laying out the illustrations",
  "Setting the scene",
];

/**
 * A stage for the reader's messages (couldn't open): the empire's
 * painting full-bleed behind scrims and grain, the message at the lower left.
 * The route is a fixed-height screen, so the art layer stays put and the
 * content layer scrolls on short landscape phones.
 */
function ReaderStage({
  empire,
  backHref,
  backLabel,
  children,
}: {
  empire?: Empire;
  backHref: string;
  backLabel: string;
  children: React.ReactNode;
}) {
  const reduceMotion = useReducedMotion();
  const arrive = useTravelStore((s) => s.arrive);
  useEffect(() => arrive(), [arrive]);
  return (
    <main className="on-dark relative h-full min-h-0 overflow-hidden bg-indigo-night text-ink">
      <StageBackdrop src={empire?.imageUrl || null} alt="" color={empire?.color} push={!reduceMotion} />
      <StageContent
        top={
          <div className="shrink-0 px-1.5 pt-1.5 sm:px-3 sm:pt-3">
            <Link
              href={backHref}
              className={cn(
                buttonVariants({ variant: "outline-dark", size: "md" }),
                "max-w-full gap-2 rounded-full border-tint/15 bg-indigo-night/85 px-4 light:bg-paper [&_svg]:size-5",
              )}
            >
              <ArrowLeft aria-hidden />
              <span className="truncate">{backLabel}</span>
            </Link>
          </div>
        }
      >
        {children}
      </StageContent>
    </main>
  );
}

// useSearchParams needs a Suspense boundary in a client page (Next 16).
export function StoryScreen() {
  const say = useSay();
  return (
    <Suspense
      fallback={
        <main className="flex h-full min-h-0 items-center justify-center bg-indigo-night">
          <LeafLoader label={say("Opening the story")} onDark />
        </main>
      }
    >
      <StoryReader />
    </Suspense>
  );
}

function StoryReader() {
  const say = useSay();
  const params = useParams<{ empireId: string; storyId: string }>();
  const { empireId, storyId } = params;
  // ?page=N (1-based) opens straight at that page, e.g. from a bookmark.
  const search = useSearchParams();
  const requestedPage = Number(search.get("page"));
  const startPage = Number.isInteger(requestedPage) && requestedPage > 0 ? requestedPage : null;
  const empire = empires.find((e) => e.id === empireId);
  const empireName = empire?.name || "empire";
  const recordStoryOpened = useUiStore((s) => s.recordStoryOpened);
  const start = useNavigationProgress((s) => s.start);
  const done = useNavigationProgress((s) => s.done);

  const [fetched, setStory] = useState<Story | null>(null);
  const story = useStoryInLanguage(fetched);
  const tamil = useLanguageStore((s) => s.language === "ta");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [phraseIndex, setPhraseIndex] = useState(0);
  const [attempt, setAttempt] = useState(0);

  // Asked for beside the story, not after it: useStoryInLanguage then finds the words already on their way.
  useEffect(() => {
    if (tamil && storyId) api.getStoryText(storyId, "ta").catch(() => {});
  }, [tamil, storyId]);

  useEffect(() => {
    if (!storyId) return;
    let cancelled = false;
    const key = `story-${storyId}`;

    const cached = getCachedStory(storyId);
    if (cached) {
      // Synchronous on purpose: a story already fetched opens without a loading screen.
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setStory(cached);
      setLoading(false);
      recordStoryOpened(storyId);
      return;
    }

    start(key);
    const fetchStory = async () => {
      try {
        setLoading(true);
        setError("");
        const data = await api.getStory(storyId);
        if (cancelled) return;
        setStory(data);
        recordStoryOpened(storyId);
      } catch (err) {
        if (cancelled) return;
        // The library answered, and has no such story: trying again would not help.
        if (err instanceof Error && err.message === "Story not found") return;
        setError("The story didn't load. Check your connection and try again in a moment.");
        console.error(err);
      } finally {
        if (cancelled) return;
        setLoading(false);
        done(key);
      }
    };
    fetchStory();
    return () => {
      cancelled = true;
      done(key);
    };
  }, [storyId, attempt, recordStoryOpened, start, done]);

  useEffect(() => {
    if (!loading) return;
    const id = window.setInterval(() => {
      setPhraseIndex((i) => (i + 1) % LOADING_PHRASES.length);
    }, 1800);
    return () => window.clearInterval(id);
  }, [loading]);

  if (loading || (fetched && !story)) {
    return (
      <main className="flex h-full min-h-0 items-center justify-center bg-indigo-night">
        <LeafLoader label={say(LOADING_PHRASES[phraseIndex])} onDark />
      </main>
    );
  }

  const backHref = empire ? `/empires/${empireId}/` : "/empires/";
  const backLabel = say(empire ? empire.name : "All empires");

  if (error || !story) {
    return (
      <ReaderStage empire={empire} backHref={backHref} backLabel={backLabel}>
        <p className="hud-label text-gold-ink">{say(empire ? empire.name : "Tales of Indian Empires")}</p>
        <h1 className="mt-4 text-display-2 text-balance">{say("We couldn't open this story")}</h1>
        <p className="mt-4 max-w-[52ch] text-[1.125rem] leading-relaxed text-ink-soft">
          {say(error || "This story isn't in the library any more. Pick another one from the shelf.")}
        </p>
        <div className="mt-7 flex flex-wrap gap-3">
          {error ? (
            <button type="button" onClick={() => setAttempt((n) => n + 1)} className={buttonVariants({ variant: "primary", size: "lg" })}>
              <RefreshCw aria-hidden />
              {say("Try again")}
            </button>
          ) : null}
          <Link href={backHref} className={buttonVariants({ variant: error ? "outline-dark" : "primary", size: "lg" })}>
            <ArrowLeft aria-hidden />
            {empire ? say("Back to the {0}", empireName) : say("Browse all empires")}
          </Link>
        </div>
      </ReaderStage>
    );
  }

  return (
    <main className="flex h-full min-h-0 flex-col overflow-hidden">
      {/* Keyed so "Next story" from the end card starts fresh on the title card. */}
      <BookReader
        key={story.id}
        story={story}
        english={fetched}
        initialPage={startPage ? startPage - 1 : 0}
        initialView={startPage ? "reading" : "title"}
        initialAsk={startPage !== null && search.get("ask") === "1"}
      />
    </main>
  );
}
