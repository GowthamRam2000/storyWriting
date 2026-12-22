"use client";

import { useParams, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import { useReducedMotion } from "framer-motion";
import BookReader from "@/components/reader/BookReader";
import { Story } from "@/types";
import { empires } from "@/lib/empires";
import { useAuthStore } from "@/stores/authStore";
import { useUiStore } from "@/stores/uiStore";
import { api, getCachedStory } from "@/lib/api";
import { StageBackdrop, StageContent } from "@/components/reader/Stage";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { buttonVariants } from "@/components/ui/button";
import type { Empire } from "@/types";
import { useNavigationProgress } from "@/components/ui/NavigationProgress";
import { useTravelStore } from "@/stores/travelStore";
import { cn } from "@/lib/utils";

const LOADING_PHRASES = [
  "Opening the story",
  "Gathering the pages",
  "Lighting the lamps",
  "Laying out the illustrations",
  "Setting the scene",
];

/**
 * A stage for the reader's messages (sign in, couldn't open): the empire's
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
                "max-w-full gap-2 rounded-full border-tint/15 bg-indigo-night/45 px-4 backdrop-blur-sm [&_svg]:size-5",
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

const STAGE_LINK =
  "inline-flex min-h-11 items-center text-[0.95rem] text-ink-soft underline decoration-turmeric decoration-2 underline-offset-4 hover:text-ink hover:decoration-ink";

// useSearchParams needs a Suspense boundary in a client page (Next 16).
export default function StoryReaderPage() {
  return (
    <Suspense
      fallback={
        <main className="flex h-full min-h-0 items-center justify-center bg-indigo-night">
          <LeafLoader label="Opening the story" onDark />
        </main>
      }
    >
      <StoryReader />
    </Suspense>
  );
}

function StoryReader() {
  const params = useParams<{ empireId: string; storyId: string }>();
  const { empireId, storyId } = params;
  // ?page=N (1-based) opens straight at that page, e.g. from a bookmark.
  const requestedPage = Number(useSearchParams().get("page"));
  const startPage = Number.isInteger(requestedPage) && requestedPage > 0 ? requestedPage : null;
  const empire = empires.find((e) => e.id === empireId);
  const empireName = empire?.name || "empire";
  const { user, initialized } = useAuthStore();
  const recordStoryOpened = useUiStore((s) => s.recordStoryOpened);
  const start = useNavigationProgress((s) => s.start);
  const done = useNavigationProgress((s) => s.done);

  const [story, setStory] = useState<Story | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [phraseIndex, setPhraseIndex] = useState(0);

  useEffect(() => {
    if (!storyId || !user) return;
    let cancelled = false;
    const key = `story-${storyId}`;

    const cached = getCachedStory(storyId);
    if (cached) {
      setStory(cached);
      setLoading(false);
      recordStoryOpened(storyId);
      return;
    }

    start(key);
    const fetchStory = async () => {
      try {
        setLoading(true);
        const data = await api.getStory(storyId);
        if (cancelled) return;
        setStory(data);
        recordStoryOpened(storyId);
      } catch (err) {
        if (cancelled) return;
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
  }, [storyId, user, recordStoryOpened, start, done]);

  useEffect(() => {
    if (!loading) return;
    const id = window.setInterval(() => {
      setPhraseIndex((i) => (i + 1) % LOADING_PHRASES.length);
    }, 1800);
    return () => window.clearInterval(id);
  }, [loading]);

  if (!initialized || (user && loading)) {
    return (
      <main className="flex h-full min-h-0 items-center justify-center bg-indigo-night">
        <LeafLoader label={LOADING_PHRASES[phraseIndex]} onDark />
      </main>
    );
  }

  const redirect = `/empires/${empireId}/story/${storyId}/${startPage ? `?page=${startPage}` : ""}`;

  const backHref = empire ? `/empires/${empireId}/` : "/empires/";
  const backLabel = empire ? empire.name : "All empires";

  if (!user) {
    return (
      <ReaderStage empire={empire} backHref={backHref} backLabel={backLabel}>
        <p className="hud-label text-gold-ink">
          {empire ? empire.name : "Indian Empires"}
          {empire?.timePeriod ? <span className="text-ink-soft"> · {empire.timePeriod}</span> : null}
        </p>
        <h1 className="mt-4 text-display-1 text-balance motion-safe:animate-[title-rise_800ms_var(--ease-page)_both] [@media(max-height:520px)]:mt-2 [@media(max-height:520px)]:text-[2.25rem]">
          Sign in to read
        </h1>
        <p className="mt-4 max-w-[52ch] text-[1.125rem] leading-relaxed text-ink/90 sm:text-[1.25rem]">
          You need a free account to read the full stories.
        </p>
        <p className="mt-2 max-w-[52ch] text-[1.0625rem] leading-relaxed text-ink-soft">
          If you are under 18, a parent or guardian approves your account.
        </p>
        <div className="mt-7 flex flex-col gap-3 min-[420px]:flex-row min-[420px]:flex-wrap [@media(max-height:520px)]:mt-5">
          <Link
            href={`/auth/login/?redirect=${encodeURIComponent(redirect)}`}
            className={buttonVariants({ variant: "primary", size: "lg" })}
          >
            Sign in
          </Link>
          <Link
            href={`/auth/register/?redirect=${encodeURIComponent(redirect)}`}
            className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "bg-indigo-night/45 backdrop-blur-sm")}
          >
            Create a free account
          </Link>
        </div>
        <p className="mt-6 flex flex-wrap gap-x-6 gap-y-1">
          <Link href="/about/" className={STAGE_LINK}>
            About
          </Link>
          <Link href="/terms/" className={STAGE_LINK}>
            Terms
          </Link>
          <Link href="/disclaimer/" className={STAGE_LINK}>
            Disclaimer
          </Link>
        </p>
      </ReaderStage>
    );
  }

  if (error || !story) {
    return (
      <ReaderStage empire={empire} backHref={backHref} backLabel={backLabel}>
        <p className="hud-label text-gold-ink">{empire ? empire.name : "Indian Empires"}</p>
        <h1 className="mt-4 text-display-2 text-balance">We couldn&apos;t open this story</h1>
        <p className="mt-4 max-w-[52ch] text-[1.125rem] leading-relaxed text-ink-soft">
          {error || "This story isn't in the library any more. Pick another one from the shelf."}
        </p>
        <Link href={backHref} className={cn(buttonVariants({ variant: "primary", size: "lg" }), "mt-7")}>
          <ArrowLeft aria-hidden />
          {empire ? `Back to the ${empireName}` : "Browse all empires"}
        </Link>
      </ReaderStage>
    );
  }

  return (
    <main className="flex h-full min-h-0 flex-col overflow-hidden">
      {/* Keyed so "Next story" from the end card starts fresh on the title card. */}
      <BookReader
        key={story.id}
        story={story}
        initialPage={startPage ? startPage - 1 : 0}
        initialView={startPage ? "reading" : "title"}
      />
    </main>
  );
}
