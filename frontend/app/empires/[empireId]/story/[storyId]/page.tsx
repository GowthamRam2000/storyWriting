"use client";

import { useParams, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import BookReader from "@/components/reader/BookReader";
import { Story } from "@/types";
import { empires } from "@/lib/empires";
import { useAuthStore } from "@/stores/authStore";
import { useUiStore } from "@/stores/uiStore";
import { apiUrl } from "@/lib/backend-url";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { buttonVariants } from "@/components/ui/button";
import { useNavigationProgress } from "@/components/ui/NavigationProgress";
import { cn } from "@/lib/utils";

const LOADING_PHRASES = [
  "Opening the story",
  "Gathering the pages",
  "Lighting the lamps",
  "Laying out the illustrations",
  "Setting the scene",
];

function ReaderMessage({ children }: { children: React.ReactNode }) {
  return (
    <main className="flex h-full min-h-0 items-center justify-center overflow-y-auto bg-[#EDE2C4] px-4 py-10">
      <div className="w-full max-w-md rounded-[var(--radius-card)] border border-[#DCCCA2] bg-[#F8F1DE] p-6 text-ink sm:p-8">
        {children}
      </div>
    </main>
  );
}

// useSearchParams needs a Suspense boundary in a client page (Next 16).
export default function StoryReaderPage() {
  return (
    <Suspense fallback={<main className="flex flex-1 items-center justify-center"><LeafLoader label="Opening the story" /></main>}>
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
    start(key);

    const fetchStory = async () => {
      try {
        setLoading(true);
        const res = await fetch(apiUrl(`/stories/${storyId}`));
        if (cancelled) return;
        if (!res.ok) throw new Error("Failed to fetch story");
        const data = (await res.json()) as Story;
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
      <main className="flex h-full min-h-0 items-center justify-center bg-[#EDE2C4]">
        <LeafLoader label={LOADING_PHRASES[phraseIndex]} />
      </main>
    );
  }

  const redirect = `/empires/${empireId}/story/${storyId}/${startPage ? `?page=${startPage}` : ""}`;

  if (!user) {
    return (
      <ReaderMessage>
        <h1 className="font-display text-[1.75rem] font-bold leading-tight tracking-[-0.015em]">Sign in to read</h1>
        <p className="mt-3 text-[1.0625rem] leading-relaxed text-ink-soft">
          You need a free account to read the full stories.
        </p>
        <p className="mt-2 text-[1.0625rem] leading-relaxed text-ink-soft">
          If you are under 18, a parent or guardian approves your account.
        </p>
        <div className="mt-6 flex flex-col gap-3 sm:flex-row">
          <Link
            href={`/auth/login/?redirect=${encodeURIComponent(redirect)}`}
            className={buttonVariants({ variant: "primary", size: "lg" })}
          >
            Sign in
          </Link>
          <Link
            href={`/auth/register/?redirect=${encodeURIComponent(redirect)}`}
            className={cn(
              buttonVariants({ variant: "outline", size: "lg" }),
              "border-[#D2BF8E] bg-transparent hover:bg-[#EFE5CA]",
            )}
          >
            Create a free account
          </Link>
        </div>
        <p className="mt-6 flex flex-wrap gap-x-5 gap-y-1 text-sm text-ink-soft">
          <Link href="/about/" className="underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink">
            About
          </Link>
          <Link href="/terms/" className="underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink">
            Terms
          </Link>
          <Link href="/disclaimer/" className="underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink">
            Disclaimer
          </Link>
        </p>
      </ReaderMessage>
    );
  }

  if (error || !story) {
    return (
      <ReaderMessage>
        <h1 className="font-display text-[1.75rem] font-bold leading-tight tracking-[-0.015em]">
          We couldn&apos;t open this story
        </h1>
        <p className="mt-3 text-[1.0625rem] leading-relaxed text-ink-soft">
          {error || "This story isn't in the library any more. Pick another one from the shelf."}
        </p>
        <Link href={`/empires/${empireId}/`} className={cn(buttonVariants({ variant: "primary", size: "lg" }), "mt-6")}>
          <ArrowLeft aria-hidden />
          Back to the {empireName}
        </Link>
      </ReaderMessage>
    );
  }

  return (
    <main className="flex h-full min-h-0 flex-col overflow-hidden">
      <BookReader
        story={story}
        initialPage={startPage ? startPage - 1 : 0}
        initialView={startPage ? "reading" : "title"}
      />
    </main>
  );
}
